"""Chat-only boundary; không đổi validation, audit hoặc HTTP semantics legacy."""
from datetime import datetime, timedelta, timezone
from functools import wraps
import json
import os
from time import monotonic
from uuid import UUID, uuid4

from flask import Blueprint, jsonify, request
from agents.explanation_agent import ExplanationAgent
from conversation.contracts import ConversationError
from conversation.limits import ChatLimits
from conversation.store import ConversationStore, StoreLimits
from coordinator.coordinator_agent import CoordinatorAgent
from core.contracts import AgentMessage
from services.llm_service import LLMError, LLMService, LLMSettings, GEMINI_FREE_MODELS

DISCLAIMER = 'Demo học thuật. Nhãn dataset và score chưa hiệu chuẩn không phải chẩn đoán hoặc xác suất mắc bệnh; không dùng để kê đơn hoặc thay đổi điều trị.'


def _body(allowed):
    if request.mimetype != 'application/json':
        raise ConversationError('unsupported_media_type')
    if request.content_length is not None and request.content_length > 16384:
        raise ConversationError('request_too_large')
    raw = request.stream.read(16385)
    if len(raw) > 16384:
        raise ConversationError('request_too_large')
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError()
            result[key] = value
        return result
    try:
        body = json.loads(raw.decode('utf-8'), object_pairs_hook=unique,
                          parse_constant=lambda _: (_ for _ in ()).throw(ValueError()))
    except (ValueError, UnicodeError, RecursionError):
        raise ConversationError('invalid_request') from None
    if not isinstance(body, dict) or set(body) - set(allowed):
        raise ConversationError('invalid_request')
    return body


def _uuid(value):
    try:
        return str(UUID(value))
    except (ValueError, TypeError, AttributeError):
        raise ConversationError('invalid_request') from None


def _revision(value):
    if type(value) is not int or value < 0:
        raise ConversationError('invalid_request')
    return value


def _action(raw):
    if not isinstance(raw, dict):
        raise ConversationError('invalid_action')
    name = raw.get('type')
    keys = {'switch_subject': {'type'}, 'confirm_assessment': {'type', 'confirmation_token'},
            'set_external_llm_consent': {'type', 'granted', 'synthetic_data_only'}}
    if not isinstance(name, str) or name not in keys or set(raw) != keys[name]:
        raise ConversationError('invalid_action')
    if name == 'confirm_assessment' and (not isinstance(raw['confirmation_token'], str)
            or not 1 <= len(raw['confirmation_token']) <= 128):
        raise ConversationError('invalid_action')
    if name == 'set_external_llm_consent' and any(type(raw[key]) is not bool
            for key in ('granted', 'synthetic_data_only')):
        raise ConversationError('invalid_action')
    return raw


def create_chat_blueprint(legacy, *, store=None, llm=None, coordinator=None, clock=monotonic):
    bp = Blueprint('chat', __name__, url_prefix='/api/chat')
    configuration_error = False
    try:
        store = store if store is not None else ConversationStore(StoreLimits.from_env(), clock=clock)
        llm = llm if llm is not None else LLMService(LLMSettings.from_env())
        quota = int(os.getenv('CHAT_PROCESS_TOKEN_BUDGET', '600000'))
        if quota <= 0:
            raise ValueError()
        limits = ChatLimits(clock=clock, process_tokens=quota)
        coordinator = coordinator if coordinator is not None else CoordinatorAgent(
            legacy.agents['patient_data'], legacy.agents['dl_prediction'],
            legacy.agents['rule_based'], legacy.agents['kg_rag'],
            explanation_agent=ExplanationAgent(llm), chat_llm=llm)
    except (ValueError, TypeError):
        configuration_error = True

    def guard(fn):
        @wraps(fn)
        def call():
            rid = str(uuid4())
            try:
                if configuration_error:
                    raise ConversationError('chat_not_configured')
                response, status = fn(rid)
            except ConversationError as exc:
                code = exc.code
                status = (404 if code == 'conversation_unavailable' else 413 if code == 'request_too_large'
                    else 415 if code == 'unsupported_media_type' else 503 if code == 'chat_not_configured'
                    else 409 if code in ('conversation_busy', 'revision_conflict', 'duplicate_message_conflict',
                        'duplicate_response_expired', 'assessment_confirmation_stale', 'conversation_turn_limit')
                    else 429 if code in ('capacity_exceeded', 'state_too_large', 'chat_rate_limited')
                    else 500 if code == 'turn_execution_error' else 400)
                response = {**AgentMessage(rid, 'coordinator', 'error', version='chat-v1',
                    payload={'error_type': code}, error='Chưa thể xử lý yêu cầu chat; hãy kiểm tra trạng thái và dữ liệu.').to_dict(),
                    'disclaimer': DISCLAIMER}
            except Exception:
                status = 500
                response = {**AgentMessage(rid, 'coordinator', 'error', version='chat-v1',
                    payload={'error_type': 'chat_execution_error'}, error='Chat chưa thể xử lý yêu cầu.').to_dict(),
                    'disclaimer': DISCLAIMER}
            result = jsonify(response)
            result.status_code = status
            result.headers['Cache-Control'] = 'no-store'
            if status == 429:
                result.headers['Retry-After'] = '900'
            return result
        return call

    @bp.post('/conversations')
    @guard
    def create(rid):
        body = _body({'external_llm_consent', 'synthetic_data_only'})
        if any(type(value) is not bool for value in body.values()):
            raise ConversationError('invalid_request')
        limits.take('create')
        consent = ({'provider': llm.settings.provider, 'model': llm.settings.model,
                    'data_policy': 'synthetic_only'} if body.get('external_llm_consent') is True
                    and body.get('synthetic_data_only') is True else None)
        handle = store.create(consent=consent)
        ttl = min(store.limits.idle_ttl, store.limits.max_lifetime)
        return {**AgentMessage(rid, 'coordinator', 'ok', version='chat-v1', payload={
            'conversation_id': handle.conversation_id, 'conversation_token': handle.token,
            'revision': 0, 'expires_at': (datetime.now(timezone.utc) + timedelta(seconds=ttl)).isoformat(),
            'external_processing': consent is not None and llm.settings.enabled,
            'provider': 'gemini', 'model': llm.settings.model if llm.settings.model in GEMINI_FREE_MODELS else 'unsupported',
            'data_policy': 'synthetic_only', 'synthetic_data_only': body.get('synthetic_data_only', False),
        }).to_dict(), 'disclaimer': DISCLAIMER}, 201

    @bp.post('')
    @guard
    def turn(rid):
        body = _body({'conversation_id', 'client_message_id', 'expected_revision', 'message', 'action'})
        if (set(body) not in ({'conversation_id', 'client_message_id', 'expected_revision', 'message'},
                             {'conversation_id', 'client_message_id', 'expected_revision', 'action'})):
            raise ConversationError('invalid_request')
        cid, mid = _uuid(body['conversation_id']), _uuid(body['client_message_id'])
        revision = _revision(body['expected_revision'])
        if 'message' in body:
            if not isinstance(body['message'], str) or not 1 <= len(body['message'].strip()) <= 2000:
                raise ConversationError('invalid_request')
            content = {'message': body['message']}
        else:
            content = {'action': _action(body['action'])}
        def operation(state):
            limits.take(cid)
            message = coordinator.run_chat(state=state, request_id=rid, client_message_id=mid,
                now=clock(), budget=limits.budget(llm.settings), **content)
            remaining = min(store.limits.idle_ttl, state.created_at + store.limits.max_lifetime - clock())
            return {**message.payload, '_request_id': message.request_id, '_evidence': message.evidence,
                    'expires_at': (datetime.now(timezone.utc) + timedelta(seconds=max(0, remaining))).isoformat()}
        result = store.execute(cid, request.headers.get('X-Conversation-Token', ''),
            client_message_id=mid, expected_revision=revision, request=content, operation=operation)
        data = result.response
        origin, evidence = data.pop('_request_id'), data.pop('_evidence')
        return {**AgentMessage(origin, 'coordinator', 'ok', version='chat-v1', payload=data,
                              evidence=evidence).to_dict(), 'disclaimer': DISCLAIMER}, 200

    @bp.post('/reset')
    @guard
    def reset(rid):
        body = _body({'conversation_id', 'expected_revision'})
        if set(body) != {'conversation_id', 'expected_revision'}:
            raise ConversationError('invalid_request')
        store.reset(_uuid(body['conversation_id']), request.headers.get('X-Conversation-Token', ''),
                    _revision(body['expected_revision']))
        return {**AgentMessage(rid, 'coordinator', 'ok', version='chat-v1',
                    payload={'reset': True}).to_dict(), 'disclaimer': DISCLAIMER}, 200

    return bp, {'store': store, 'llm': llm, 'coordinator': coordinator}
