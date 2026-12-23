"""Bounded, atomic in-memory transactions; không ghi DB/log hoặc gọi Agent."""
from __future__ import annotations

from copy import deepcopy
from dataclasses import asdict, dataclass, field
import hmac
import json
import os
import secrets
from hashlib import sha256
from threading import Lock
from time import monotonic
from typing import Any, Callable
from uuid import UUID, uuid4

from conversation.contracts import (
    ConversationError, ConversationHandle, ConversationState, Message, TurnResult,
)


def json_bytes(value: Any) -> bytes:
    try:
        return json.dumps(value, ensure_ascii=False, allow_nan=False, sort_keys=True,
                          separators=(',', ':')).encode('utf-8')
    except (ValueError, TypeError, RecursionError, UnicodeError):
        raise ConversationError('invalid_json_data') from None


@dataclass(frozen=True)
class StoreLimits:
    idle_ttl: int = 1800
    max_lifetime: int = 7200
    max_conversations: int = 100
    history_turns: int = 20
    max_turns: int = 100
    max_state_bytes: int = 256 * 1024
    max_store_bytes: int = 16 * 1024 * 1024

    def __post_init__(self):
        if any(type(v) is not int or v <= 0 for v in asdict(self).values()):
            raise ConversationError('invalid_store_limits')

    @classmethod
    def from_env(cls, env=None):
        values = os.environ if env is None else env
        names = {'idle_ttl': 'CHAT_IDLE_TTL_SECONDS', 'max_lifetime': 'CHAT_MAX_LIFETIME_SECONDS',
                 'max_conversations': 'CHAT_MAX_CONVERSATIONS', 'history_turns': 'CHAT_HISTORY_TURNS',
                 'max_turns': 'CHAT_MAX_TURNS', 'max_state_bytes': 'CHAT_MAX_STATE_BYTES',
                 'max_store_bytes': 'CHAT_MAX_STORE_BYTES'}
        try:
            defaults = cls()
            return cls(**{key: int(values.get(name, str(getattr(defaults, key))))
                          for key, name in names.items()})
        except (ValueError, TypeError):
            raise ConversationError('invalid_store_limits') from None


@dataclass(repr=False)
class _Entry:
    state: ConversationState
    token: str
    size: int
    lock: Any = field(default_factory=Lock)


class ConversationStore:
    def __init__(self, limits: StoreLimits | None = None, *, clock=monotonic):
        self.limits = limits or StoreLimits()
        self._clock = clock
        self._entries: dict[str, _Entry] = {}
        self._registry = Lock()

    def _expired(self, state: ConversationState, now: float) -> bool:
        return (now - state.created_at >= self.limits.max_lifetime
                or now - state.updated_at >= self.limits.idle_ttl)

    def _prune(self, now: float):
        # Registry held. Busy entries remain pinned; their commit rechecks expiry.
        for cid, entry in list(self._entries.items()):
            if self._expired(entry.state, now) and entry.lock.acquire(blocking=False):
                del self._entries[cid]
                entry.lock.release()

    def cleanup(self) -> int:
        with self._registry:
            before = len(self._entries)
            self._prune(self._clock())
            return before - len(self._entries)

    def _size(self, state: ConversationState) -> int:
        return len(json_bytes(asdict(state)))

    def _check_capacity(self, size: int, replacing: int = 0):
        if size > self.limits.max_state_bytes:
            raise ConversationError('state_too_large')
        if sum(e.size for e in self._entries.values()) - replacing + size > self.limits.max_store_bytes:
            raise ConversationError('capacity_exceeded')

    def create(self, *, consent: dict[str, str] | None = None) -> ConversationHandle:
        with self._registry:
            now = self._clock()
            self._prune(now)
            if len(self._entries) >= self.limits.max_conversations:
                raise ConversationError('capacity_exceeded')
            cid, token = str(uuid4()), secrets.token_urlsafe(32)
            state = ConversationState(cid, now, now)
            state.consent = deepcopy(consent)
            size = self._size(state)
            self._check_capacity(size)
            self._entries[cid] = _Entry(state, token, size)
            return ConversationHandle(cid, token)

    def _acquire(self, cid: str, token: str) -> _Entry:
        with self._registry:
            self._prune(self._clock())
            entry = self._entries.get(cid) if isinstance(cid, str) else None
            if (entry is None or not isinstance(token, str)
                    or not hmac.compare_digest(entry.token.encode(), token.encode())):
                raise ConversationError('conversation_unavailable')
            if not entry.lock.acquire(blocking=False):
                raise ConversationError('conversation_busy')
            return entry

    def snapshot(self, cid: str, token: str) -> ConversationState:
        entry = self._acquire(cid, token)
        try:
            return deepcopy(entry.state)
        finally:
            entry.lock.release()

    def reset(self, cid: str, token: str, expected_revision: int):
        entry = self._acquire(cid, token)
        try:
            self._revision(entry.state, expected_revision)
            with self._registry:
                del self._entries[cid]
        finally:
            entry.lock.release()

    @staticmethod
    def _revision(state: ConversationState, expected: int):
        if type(expected) is not int or expected < 0 or state.revision != expected:
            raise ConversationError('revision_conflict')

    def execute(self, cid: str, token: str, *, client_message_id: str,
                expected_revision: int, request: dict[str, Any],
                operation: Callable[[ConversationState], dict[str, Any]]) -> TurnResult:
        try:
            client_message_id = str(UUID(client_message_id))
        except (ValueError, TypeError, AttributeError):
            raise ConversationError('invalid_message_id') from None
        if (not isinstance(request, dict) or set(request) not in ({'message'}, {'action'})
                or ('message' in request and (not isinstance(request['message'], str)
                    or not 1 <= len(request['message'].strip()) <= 2000))
                or ('action' in request and not isinstance(request['action'], dict))):
            raise ConversationError('invalid_turn_request')
        request = deepcopy(request)
        encoded_request = json_bytes(request)
        if len(encoded_request) > 16 * 1024:
            raise ConversationError('request_too_large')
        identity = sha256(encoded_request).hexdigest()
        entry = self._acquire(cid, token)
        try:
            original = entry.state
            prior = original.receipts.get(client_message_id)
            if prior is not None:
                if prior['request'] != identity:
                    raise ConversationError('duplicate_message_conflict')
                if prior.get('response') is None:
                    raise ConversationError('duplicate_response_expired')
                return TurnResult(deepcopy(prior['response']), prior['revision'], True)
            self._revision(original, expected_revision)
            if len(original.receipts) >= self.limits.max_turns:
                raise ConversationError('conversation_turn_limit')
            draft = deepcopy(original)
            try:
                response = deepcopy(operation(draft))
            except ConversationError:
                raise
            except Exception:
                raise ConversationError('turn_execution_error') from None
            if not isinstance(response, dict) or not isinstance(response.get('answer'), str):
                raise ConversationError('invalid_turn_response')
            json_bytes(response)
            now = self._clock()
            if self._expired(original, now):
                with self._registry:
                    del self._entries[cid]
                raise ConversationError('conversation_unavailable')
            draft.revision = original.revision + 1
            draft.created_at, draft.updated_at = original.created_at, now
            draft.conversation_id = cid
            subject = draft.patient.subject_id
            text = request.get('message', '')
            from conversation.privacy import sanitize_message
            text, _ = sanitize_message(draft, text)
            draft.history.extend([
                Message(client_message_id, 'user', text, subject),
                Message(str(uuid4()), 'assistant', response['answer'], subject),
            ])
            if len(draft.history) > self.limits.history_turns * 2:
                draft.history = draft.history[-self.limits.history_turns * 2:]
                draft.history_truncated = True
            # Old request receipts prevent re-execution even after history eviction.
            draft.receipts[client_message_id] = {
                'request': identity, 'response': response, 'revision': draft.revision,
            }
            ids = list(draft.receipts)
            for old_id in ids[:-self.limits.history_turns]:
                draft.receipts[old_id]['response'] = None
            size = self._size(draft)
            with self._registry:
                self._prune(now)
                self._check_capacity(size, replacing=entry.size)
                entry.state, entry.size = deepcopy(draft), size
            return TurnResult(deepcopy(response), draft.revision)
        finally:
            entry.lock.release()
