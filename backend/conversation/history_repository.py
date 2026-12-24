"""Local SQLite history, separate from audit; atomic turns and capability ownership."""
from contextlib import contextmanager
from copy import deepcopy
from dataclasses import asdict, fields
from datetime import datetime, timezone
from hashlib import sha256
import hmac
import json
import os
from pathlib import Path
import secrets
import sqlite3
from threading import Lock
from time import time, monotonic
from uuid import UUID, uuid4

from conversation.contracts import ConversationError, ConversationHandle, ConversationState, Message, PatientContext, TurnResult
from conversation.store import StoreLimits, json_bytes
from conversation.privacy import hard_private

ROOT = Path(__file__).resolve().parents[2]


def digest(value):
    return sha256(value.encode('utf-8')).hexdigest()


def utc(value):
    return datetime.fromtimestamp(value, timezone.utc).isoformat()


def without_confirmation(value):
    if isinstance(value, dict):
        return {key: None if key == 'confirmation' else False if key == 'confirmation_required'
                else without_confirmation(item) for key, item in value.items()}
    if isinstance(value, list):
        return [without_confirmation(item) for item in value]
    return value


def encode_state(state):
    value = without_confirmation(asdict(state))
    value['receipts'] = {}  # Persistent idempotency uses request hashes in a separate table.
    return json_bytes(value).decode('utf8')


def decode_state(raw, now):
    value = json.loads(raw)
    if set(value) - {field.name for field in fields(ConversationState)}:
        raise ConversationError('history_schema_unavailable')
    value['patient'] = PatientContext(**value['patient'])
    value['patient'].confirmation = None
    value['history'] = [Message(**item) for item in value['history']]
    value['created_at'] = value['updated_at'] = now  # Never restore monotonic timestamps across processes.
    return ConversationState(**value)


class ChatHistoryRepository:
    SCHEMA_VERSION = 1

    def __init__(self, path=None, *, wall_clock=time, max_bytes=64 * 1024 * 1024):
        self.path = Path(path or os.getenv('CHAT_HISTORY_PATH', 'outputs/chat_history.sqlite3'))
        if not self.path.is_absolute():
            self.path = ROOT / self.path
        audit = Path(os.getenv('AUDIT_DB_PATH', 'outputs/audit.sqlite3'))
        if not audit.is_absolute():
            audit = ROOT / audit
        if self.path.resolve() == audit.resolve():
            raise ConversationError('invalid_history_path')
        self.wall_clock, self.max_bytes = wall_clock, max_bytes
        self._migration_lock = Lock()

    @contextmanager
    def connection(self, *, write=False):
        db = None
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            db = sqlite3.connect(self.path, timeout=.15, isolation_level=None)
            db.row_factory = sqlite3.Row
            db.execute('PRAGMA foreign_keys=ON')
            db.execute('PRAGMA busy_timeout=150')
            with self._migration_lock:
                version = db.execute('PRAGMA user_version').fetchone()[0]
                if version not in (0, self.SCHEMA_VERSION):
                    raise ConversationError('history_schema_unavailable')
                if version == 0:
                    existing = {row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")}
                    if existing:
                        raise ConversationError('history_schema_unavailable')
                    db.execute('PRAGMA journal_mode=WAL')
                    db.executescript('''BEGIN IMMEDIATE;
                        CREATE TABLE IF NOT EXISTS chat_workspaces (
                            id TEXT PRIMARY KEY, token_hash TEXT NOT NULL UNIQUE, created REAL NOT NULL);
                        CREATE TABLE IF NOT EXISTS chat_conversations (
                            id TEXT PRIMARY KEY, owner TEXT NOT NULL REFERENCES chat_workspaces(id),
                            title TEXT NOT NULL, custom_title INTEGER NOT NULL DEFAULT 0,
                            created REAL NOT NULL, updated REAL NOT NULL, revision INTEGER NOT NULL,
                            state TEXT NOT NULL, session_hash TEXT NOT NULL,
                            issued REAL NOT NULL, expires REAL NOT NULL);
                        CREATE INDEX IF NOT EXISTS chat_owner_updated ON chat_conversations(owner, updated DESC);
                        CREATE TABLE IF NOT EXISTS chat_messages (
                            id TEXT NOT NULL, conversation TEXT NOT NULL REFERENCES chat_conversations(id) ON DELETE CASCADE,
                            position INTEGER NOT NULL, role TEXT NOT NULL, text TEXT NOT NULL,
                            created REAL NOT NULL, metadata TEXT,
                            PRIMARY KEY(conversation,id), UNIQUE(conversation,position));
                        CREATE TABLE IF NOT EXISTS chat_receipts (
                            conversation TEXT NOT NULL REFERENCES chat_conversations(id) ON DELETE CASCADE,
                            client_id TEXT NOT NULL, request_hash TEXT NOT NULL,
                            response TEXT NOT NULL, revision INTEGER NOT NULL,
                            PRIMARY KEY(conversation,client_id));
                        PRAGMA user_version=1;
                        COMMIT;''')
            db.execute('BEGIN IMMEDIATE' if write else 'BEGIN')
            yield db
            db.commit()
        except ConversationError:
            if db:
                db.rollback()
            raise
        except sqlite3.OperationalError as error:
            if db:
                db.rollback()
            raise ConversationError('conversation_busy' if getattr(error, 'sqlite_errorcode', None) in (5, 6)
                                    else 'history_storage_unavailable') from None
        except (sqlite3.Error, OSError, ValueError, TypeError, KeyError):
            if db:
                db.rollback()
            raise ConversationError('history_storage_unavailable') from None
        finally:
            if db:
                db.close()

    def create_workspace(self):
        token, owner = secrets.token_urlsafe(32), str(uuid4())
        with self.connection(write=True) as db:
            if db.execute('SELECT count(*) FROM chat_workspaces').fetchone()[0] >= 1000:
                raise ConversationError('history_capacity_exceeded')
            db.execute('INSERT INTO chat_workspaces VALUES (?,?,?)', (owner, digest(token), self.wall_clock()))
        return token

    def owner(self, token):
        if not isinstance(token, str) or not 24 <= len(token) <= 128:
            raise ConversationError('workspace_required')
        with self.connection() as db:
            row = db.execute('SELECT id FROM chat_workspaces WHERE token_hash=?', (digest(token),)).fetchone()
            if row is None:
                raise ConversationError('workspace_required')
            return row['id']

    @staticmethod
    def owned(db, cid, owner):
        row = db.execute('SELECT * FROM chat_conversations WHERE id=? AND owner=?', (cid, owner)).fetchone()
        if row is None:
            raise ConversationError('conversation_unavailable')
        return row

    @staticmethod
    def summary(row):
        return {'conversation_id': row['id'], 'title': row['title'], 'created_at': utc(row['created']),
                'updated_at': utc(row['updated']), 'last_activity': utc(row['updated']),
                'revision': row['revision'], 'status': 'saved'}

    def list(self, owner):
        with self.connection() as db:
            return [self.summary(row) for row in db.execute(
                'SELECT * FROM chat_conversations WHERE owner=? ORDER BY updated DESC,id LIMIT 100', (owner,))]

    def details(self, cid, owner, *, include_messages=True):
        with self.connection() as db:
            row = self.owned(db, cid, owner)
            result = self.summary(row)
            state = json.loads(row['state'])
            result.update(patient_summary=state['patient']['features'], subject_id=state['patient']['subject_id'],
                patient_revision=state['patient']['revision'], objective=state.get('objective'),
                suspended_objective=state.get('suspended_objective'),
                ai_mode=bool(state.get('consent') or state.get('demo_authorization')),
                authorization_source='explicit_consent' if state.get('consent') else 'demo_configuration'
                    if state.get('demo_authorization') else 'none')
            if include_messages:
                result['messages'] = [dict(id=item['id'], role=item['role'], text=item['text'],
                    created_at=utc(item['created']), historical=True,
                    **({'payload': json.loads(item['metadata'])} if item['metadata'] else {}))
                    for item in db.execute('SELECT * FROM chat_messages WHERE conversation=? ORDER BY position', (cid,))]
            return result

    def rename(self, cid, owner, title, revision):
        if not isinstance(title, str) or not 1 <= len(title.strip()) <= 80 or hard_private(title):
            raise ConversationError('invalid_title')
        from conversation.safety import contains_pii
        if contains_pii(title):
            raise ConversationError('invalid_title')
        with self.connection(write=True) as db:
            row = self.owned(db, cid, owner)
            if row['revision'] != revision:
                raise ConversationError('revision_conflict')
            db.execute('UPDATE chat_conversations SET title=?,custom_title=1,updated=? WHERE id=?',
                       (title.strip(), self.wall_clock(), cid))
        return self.details(cid, owner, include_messages=False)

    def delete(self, cid, owner, revision):
        with self.connection(write=True) as db:
            row = self.owned(db, cid, owner)
            if row['revision'] != revision:
                raise ConversationError('revision_conflict')
            db.execute('DELETE FROM chat_conversations WHERE id=?', (cid,))

    def check_capacity(self, db):
        size = db.execute('''SELECT
            (SELECT coalesce(sum(length(CAST(state AS BLOB))),0) FROM chat_conversations) +
            (SELECT coalesce(sum(length(CAST(text AS BLOB))+coalesce(length(CAST(metadata AS BLOB)),0)),0) FROM chat_messages) +
            (SELECT coalesce(sum(length(CAST(response AS BLOB))),0) FROM chat_receipts)''').fetchone()[0]
        if size > self.max_bytes:
            raise ConversationError('history_capacity_exceeded')


class PersistentConversationStore:
    """SQLite serializes writes for the local demo; failure rolls back message+state+receipt."""
    def __init__(self, repository, limits=None, *, clock=monotonic):
        self.repository, self.limits, self._clock = repository, limits or StoreLimits(), clock
        self._confirmations, self._live_receipts = {}, {}

    def _forget(self, cid):
        self._confirmations.pop(cid, None)
        for key in list(self._live_receipts):
            if key[0] == cid:
                self._live_receipts.pop(key, None)

    def _prune_runtime(self):
        for cid, (_, confirmation) in list(self._confirmations.items()):
            if confirmation['expires_at'] <= self._clock():
                self._forget(cid)

    def delete(self, cid, owner, revision):
        self.repository.delete(cid, owner, revision)
        self._forget(cid)

    def create(self, *, owner, consent=None, demo_authorization=None, demo_mode=False, ai_mode_disabled=False, privacy_hold=False):
        token, cid = secrets.token_urlsafe(32), str(uuid4())
        now = self.repository.wall_clock()
        state = ConversationState(cid, self._clock(), self._clock())
        state.consent, state.demo_authorization = consent, demo_authorization
        state.synthetic_demo, state.demo_mode = not privacy_hold, demo_mode
        state.privacy_hold = privacy_hold
        state.ai_mode_disabled = ai_mode_disabled
        with self.repository.connection(write=True) as db:
            if db.execute('SELECT count(*) FROM chat_conversations WHERE owner=?', (owner,)).fetchone()[0] >= 100:
                raise ConversationError('history_capacity_exceeded')
            db.execute('INSERT INTO chat_conversations VALUES (?,?,?,?,?,?,?,?,?,?,?)',
                (cid, owner, 'Cuộc trò chuyện mới', 0, now, now, 0, encode_state(state), digest(token), now,
                 now + min(self.limits.idle_ttl, self.limits.max_lifetime)))
            self.repository.check_capacity(db)
        return ConversationHandle(cid, token)

    def resume(self, cid, owner):
        token, now = secrets.token_urlsafe(32), self.repository.wall_clock()
        with self.repository.connection(write=True) as db:
            self.repository.owned(db, cid, owner)
            db.execute('UPDATE chat_conversations SET session_hash=?,issued=?,expires=? WHERE id=?',
                (digest(token), now, now + min(self.limits.idle_ttl, self.limits.max_lifetime), cid))
        self._forget(cid)
        return ConversationHandle(cid, token)

    def _state(self, db, cid, token, owner):
        self._prune_runtime()
        row = self.repository.owned(db, cid, owner)
        if (not isinstance(token, str) or not hmac.compare_digest(row['session_hash'], digest(token))
                or row['expires'] <= self.repository.wall_clock()):
            raise ConversationError('conversation_unavailable')
        state = decode_state(row['state'], self._clock())
        live = self._confirmations.get(cid)
        if (live and live[0] == row['session_hash'] and live[1]['expires_at'] > self._clock()
                and live[1]['subject_id'] == state.patient.subject_id
                and live[1]['patient_revision'] == state.patient.revision):
            state.patient.confirmation = deepcopy(live[1])
        return row, state

    def snapshot(self, cid, token, *, owner):
        with self.repository.connection() as db:
            _, state = self._state(db, cid, token, owner)
            return state

    def reset(self, cid, token, expected_revision, *, owner):
        with self.repository.connection(write=True) as db:
            row, _ = self._state(db, cid, token, owner)
            if row['revision'] != expected_revision:
                raise ConversationError('revision_conflict')
            db.execute('DELETE FROM chat_conversations WHERE id=?', (cid,))
        self._forget(cid)

    def execute(self, cid, token, *, owner, client_message_id, expected_revision, request, operation):
        try:
            mid = str(UUID(client_message_id))
        except (ValueError, TypeError):
            raise ConversationError('invalid_message_id') from None
        request_hash = digest(json_bytes(request).decode('utf8'))
        with self.repository.connection(write=True) as db:
            row, state = self._state(db, cid, token, owner)
            prior = db.execute('SELECT * FROM chat_receipts WHERE conversation=? AND client_id=?', (cid, mid)).fetchone()
            if prior:
                if prior['request_hash'] != request_hash:
                    raise ConversationError('duplicate_message_conflict')
                cached = self._live_receipts.get((cid, mid))
                response = deepcopy(cached) if cached else json.loads(prior['response'])
                return TurnResult(response, prior['revision'], True)
            if row['revision'] != expected_revision:
                raise ConversationError('revision_conflict')
            if row['revision'] >= 1000:
                raise ConversationError('conversation_turn_limit')
            try:
                response = deepcopy(operation(state))
            except ConversationError:
                raise
            except Exception:
                raise ConversationError('turn_execution_error') from None
            if not isinstance(response, dict) or not isinstance(response.get('answer'), str):
                raise ConversationError('invalid_turn_response')
            # Local history owns the submitted text. Provider sanitization is
            # a separate boundary and must never replace this source of truth.
            text = request.get('message', '')
            blocked = state.privacy_hold or hard_private(text)
            if 'action' in request:
                text = 'Thao tác hội thoại: ' + request['action'].get('type', 'unknown')
            response['user_message_display'] = text
            state.revision = row['revision'] + 1
            response['revision'] = state.revision
            expires = min(self.repository.wall_clock() + self.limits.idle_ttl, row['issued'] + self.limits.max_lifetime)
            response['expires_at'] = utc(expires)
            assistant_id = str(uuid4())
            state.history.extend([Message(mid, 'user', text, state.patient.subject_id),
                Message(assistant_id, 'assistant', response['answer'], state.patient.subject_id)])
            if len(state.history) > self.limits.history_turns * 2:
                state.history = state.history[-self.limits.history_turns * 2:]
                state.history_truncated = True
            state.structured_summary = {'topic': state.current_topic, 'objective': state.objective,
                'suspended_objective': state.suspended_objective, 'subject_id': state.patient.subject_id,
                'patient_revision': state.patient.revision, 'known_fields': list(state.patient.features)}
            encoded = encode_state(state)
            if len(encoded.encode()) > self.limits.max_state_bytes:
                raise ConversationError('state_too_large')
            saved_response = without_confirmation(response)
            encoded_response = json_bytes(saved_response).decode('utf8')
            public = {key: value for key, value in saved_response.items() if not key.startswith('_')}
            now = self.repository.wall_clock()
            for position, role, content, metadata, msg_id in (
                (state.revision * 2 - 1, 'user', text, None, mid),
                (state.revision * 2, 'assistant', response['answer'], json_bytes(public).decode('utf8'), assistant_id)):
                db.execute('INSERT INTO chat_messages VALUES (?,?,?,?,?,?,?)',
                    (msg_id, cid, position, role, content, now, metadata))
            title = row['title']
            if not row['custom_title'] and title == 'Cuộc trò chuyện mới' and not blocked:
                from services.knowledge_service import normalize
                n = normalize(text)
                for term, label in (('hba1c', 'Ý nghĩa chỉ số HbA1c'), ('type 2', 'Tìm hiểu tiểu đường type 2'),
                    ('trieu chung', 'Triệu chứng tiểu đường'), ('di kham', 'Tư vấn sàng lọc tiểu đường'),
                    ('phan tich', 'Phân tích dữ liệu giả lập'), ('tieu duong', 'Tìm hiểu bệnh tiểu đường')):
                    if term in n:
                        title = label; break
                if title == 'Cuộc trò chuyện mới':
                    title = {'KNOWLEDGE_QUERY': 'Trao đổi kiến thức tiểu đường',
                        'PERSONAL_ASSESSMENT': 'Tư vấn dữ liệu giả lập',
                        'PROVIDE_INFORMATION': 'Thông tin chủ thể giả lập',
                        'FOLLOW_UP': 'Tiếp tục trao đổi về tiểu đường',
                        'EMERGENCY': 'Trao đổi an toàn'}.get(response.get('intent'), title)
            db.execute('UPDATE chat_conversations SET state=?,revision=?,updated=?,expires=?,title=? WHERE id=?',
                (encoded, state.revision, now, expires, title, cid))
            db.execute('INSERT INTO chat_receipts VALUES (?,?,?,?,?)', (cid, mid, request_hash, encoded_response, state.revision))
            self.repository.check_capacity(db)
        if state.patient.confirmation:
            self._confirmations[cid] = (digest(token), deepcopy(state.patient.confirmation))
            self._live_receipts[(cid, mid)] = deepcopy(response)
            same = [key for key in self._live_receipts if key[0] == cid]
            for key in same[:-self.limits.history_turns]:
                self._live_receipts.pop(key, None)
            while self._live_receipts and sum(len(json_bytes(value)) for value in self._live_receipts.values()) > self.limits.max_store_bytes:
                self._live_receipts.pop(next(iter(self._live_receipts)))
        else:
            self._forget(cid)
        return TurnResult(response, state.revision)
