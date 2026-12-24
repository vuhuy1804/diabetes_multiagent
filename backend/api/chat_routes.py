"""Chat-only boundary; không đổi validation, audit hoặc HTTP semantics legacy."""
from datetime import datetime, timedelta, timezone
from functools import wraps
import json
import os
from time import monotonic
from uuid import UUID, uuid4
from urllib.parse import urlsplit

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
            'set_external_llm_consent': {'type', 'granted', 'synthetic_data_only'},
            'set_ai_mode': {'type', 'enabled'}}
    if not isinstance(name, str) or name not in keys or set(raw) != keys[name]:
        raise ConversationError('invalid_action')
    if name == 'confirm_assessment' and (not isinstance(raw['confirmation_token'], str)
            or not 1 <= len(raw['confirmation_token']) <= 128):
        raise ConversationError('invalid_action')
    if name == 'set_external_llm_consent' and any(type(raw[key]) is not bool
            for key in ('granted', 'synthetic_data_only')):
        raise ConversationError('invalid_action')
    if name == 'set_ai_mode' and type(raw['enabled']) is not bool:
        raise ConversationError('invalid_action')
    return raw


def create_chat_blueprint(legacy, *, store=None, llm=None, coordinator=None, clock=monotonic, repository=None):
    bp = Blueprint('chat', __name__, url_prefix='/api/chat')
    configuration_error = False
    history_store = None
    try:
        store = store if store is not None else ConversationStore(StoreLimits.from_env(), clock=clock)
        llm = llm if llm is not None else LLMService(LLMSettings.from_env())
        from conversation.history_repository import ChatHistoryRepository, PersistentConversationStore
        repository = repository if repository is not None else ChatHistoryRepository()
        history_store = PersistentConversationStore(repository, store.limits, clock=clock)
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
        def call(*args, **kwargs):
            rid = str(uuid4())
            try:
                if configuration_error:
                    raise ConversationError('chat_not_configured')
                response, status = fn(rid, *args, **kwargs)
            except ConversationError as exc:
                code = exc.code
                status = (401 if code == 'workspace_required' else 404 if code == 'conversation_unavailable' else 413 if code == 'request_too_large'
                    else 415 if code == 'unsupported_media_type' else 503 if code == 'chat_not_configured'
                    else 409 if code in ('conversation_busy', 'revision_conflict', 'duplicate_message_conflict',
                        'duplicate_response_expired', 'assessment_confirmation_stale', 'conversation_turn_limit')
                    else 503 if code in ('history_storage_unavailable', 'history_schema_unavailable')
                    else 429 if code in ('capacity_exceeded', 'state_too_large', 'chat_rate_limited', 'history_capacity_exceeded')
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

    def local_access():
        loopback = ('127.0.0.1', 'localhost', '::1')
        origin = request.headers.get('Origin')
        host = urlsplit('http://' + request.host).hostname
        configured = os.getenv('FLASK_HOST', '127.0.0.1')
        return (configured in loopback and request.remote_addr in loopback and host in loopback
                and (not origin or urlsplit(origin).hostname in loopback))

    def demo_enabled():
        return local_access() and os.getenv('CHAT_LOCAL_DEMO', 'true').strip().lower() == 'true'

    def owner():
        if not local_access():
            raise ConversationError('workspace_required')
        return repository.owner(request.headers.get('X-Workspace-Token', ''))

    def selected_store():
        if request.headers.get('X-Workspace-Token'):
            return history_store, {'owner': owner()}
        return store, {}

    def envelope(rid, payload, status=200):
        return {**AgentMessage(rid, 'coordinator', 'ok', version='chat-v1', payload=payload).to_dict(), 'disclaimer': DISCLAIMER}, status

    @bp.get('/policy')
    @guard
    def policy(rid):
        return envelope(rid, {'ai_available': bool(llm.settings.enabled),
            'default_ai_mode': bool(llm.settings.enabled and demo_enabled()),
            'demo_mode': demo_enabled(), 'history_available': local_access()})

    @bp.post('/workspaces')
    @guard
    def workspace(rid):
        if not local_access():
            raise ConversationError('workspace_required')
        if _body(set()):
            raise ConversationError('invalid_request')
        limits.take('create')
        return envelope(rid, {'workspace_token': repository.create_workspace()}, 201)

    @bp.get('/conversations')
    @guard
    def conversations(rid):
        return envelope(rid, {'conversations': repository.list(owner())})

    @bp.get('/conversations/<cid>')
    @guard
    def details(rid, cid):
        return envelope(rid, repository.details(_uuid(cid), owner()))

    @bp.get('/conversations/<cid>/messages')
    @guard
    def messages(rid, cid):
        return envelope(rid, {'messages': repository.details(_uuid(cid), owner())['messages']})

    @bp.patch('/conversations/<cid>')
    @guard
    def rename(rid, cid):
        body = _body({'title', 'expected_revision'})
        if set(body) != {'title', 'expected_revision'}:
            raise ConversationError('invalid_request')
        return envelope(rid, repository.rename(_uuid(cid), owner(), body['title'], _revision(body['expected_revision'])))

    @bp.delete('/conversations/<cid>')
    @guard
    def delete(rid, cid):
        body = _body({'expected_revision'})
        if set(body) != {'expected_revision'}:
            raise ConversationError('invalid_request')
        history_store.delete(_uuid(cid), owner(), _revision(body['expected_revision']))
        return envelope(rid, {'deleted': True})

    @bp.post('/conversations/<cid>/resume')
    @guard
    def resume(rid, cid):
        if _body(set()):
            raise ConversationError('invalid_request')
        cid, workspace_id = _uuid(cid), owner()
        handle = history_store.resume(cid, workspace_id)
        data = repository.details(cid, workspace_id)
        from conversation.privacy import permission
        state = history_store.snapshot(cid, handle.token, owner=workspace_id)
        grant = {'provider': llm.settings.provider, 'model': llm.settings.model, 'data_policy': 'synthetic_only'}
        return envelope(rid, {**data, 'conversation_token': handle.token,
            'external_processing': bool(llm.settings.enabled and not state.privacy_hold and permission(state) == grant
                and (state.consent is not None or demo_enabled())),
            'expires_at': (datetime.now(timezone.utc) + timedelta(seconds=min(store.limits.idle_ttl, store.limits.max_lifetime))).isoformat()})

    @bp.post('/conversations')
    @guard
    def create(rid):
        body = _body({'external_llm_consent', 'synthetic_data_only', 'ai_mode'})
        if any(type(value) is not bool for value in body.values()):
            raise ConversationError('invalid_request')
        limits.take('create')
        consent = ({'provider': llm.settings.provider, 'model': llm.settings.model,
                    'data_policy': 'synthetic_only'} if body.get('external_llm_consent') is True
                    and body.get('synthetic_data_only') is True else None)
        if body.get('ai_mode') is False:
            consent = None  # Explicit AI-off always restricts an otherwise valid grant.
        active_store, storage_options = selected_store()
        local_only = bool(storage_options and body.get('synthetic_data_only') is False)
        if local_only:
            consent = None
        demo = demo_enabled() if storage_options and not local_only else False
        demo_grant = ({'provider': llm.settings.provider, 'model': llm.settings.model,
            'data_policy': 'synthetic_only'} if demo and llm.settings.enabled
            and body.get('external_llm_consent') is not False and body.get('ai_mode', llm.settings.enabled) else None)
        handle = active_store.create(consent=consent, **storage_options,
            **({'demo_authorization': demo_grant, 'demo_mode': demo,
                'privacy_hold': local_only,
                'ai_mode_disabled': local_only or body.get('ai_mode') is False or body.get('external_llm_consent') is False} if storage_options else {}))
        ttl = min(store.limits.idle_ttl, store.limits.max_lifetime)
        return {**AgentMessage(rid, 'coordinator', 'ok', version='chat-v1', payload={
            'conversation_id': handle.conversation_id, 'conversation_token': handle.token,
            'revision': 0, 'expires_at': (datetime.now(timezone.utc) + timedelta(seconds=ttl)).isoformat(),
            'external_processing': (consent is not None or demo_grant is not None) and llm.settings.enabled,
            'authorization_source': 'explicit_consent' if consent else 'demo_configuration' if demo_grant else 'none',
            'ai_mode': bool(consent or demo_grant),
            'provider': 'gemini', 'model': llm.settings.model if llm.settings.model in GEMINI_FREE_MODELS else 'unsupported',
            'data_policy': 'synthetic_only', 'synthetic_data_only': body.get('synthetic_data_only', False),
        }).to_dict(), 'disclaimer': DISCLAIMER}, 201

    @bp.post('')
    @guard
    def turn(rid):
        active_store, storage_options = selected_store()
        body = _body({'conversation_id', 'client_message_id', 'expected_revision', 'message', 'action'})
        if (set(body) not in ({'conversation_id', 'client_message_id', 'expected_revision', 'message'},
                             {'conversation_id', 'client_message_id', 'expected_revision', 'action'})):
            raise ConversationError('invalid_request')
        cid, mid = _uuid(body['conversation_id']), _uuid(body['client_message_id'])
        revision = _revision(body['expected_revision'])
        if 'message' in body:
            if not isinstance(body['message'], str) or not body['message'].strip() or len(body['message']) > 2000:
                raise ConversationError('invalid_request')
            content = {'message': body['message']}
        else:
            content = {'action': _action(body['action'])}
        def operation(state):
            if state.demo_authorization is not None and not demo_enabled():
                state.demo_authorization = None
                state.demo_mode = False
            limits.take(cid)
            message = coordinator.run_chat(state=state, request_id=rid, client_message_id=mid,
                now=clock(), budget=limits.budget(llm.settings), **content)
            remaining = min(active_store.limits.idle_ttl, state.created_at + active_store.limits.max_lifetime - clock())
            return {**message.payload, '_request_id': message.request_id, '_evidence': message.evidence,
                    'ai_mode': bool(state.consent or state.demo_authorization),
                    'authorization_source': 'explicit_consent' if state.consent else 'demo_configuration' if state.demo_authorization else 'none',
                    'expires_at': (datetime.now(timezone.utc) + timedelta(seconds=max(0, remaining))).isoformat()}
        result = active_store.execute(cid, request.headers.get('X-Conversation-Token', ''), **storage_options,
            client_message_id=mid, expected_revision=revision, request=content, operation=operation)
        data = result.response
        origin, evidence = data.pop('_request_id'), data.pop('_evidence')
        return {**AgentMessage(origin, 'coordinator', 'ok', version='chat-v1', payload=data,
                              evidence=evidence).to_dict(), 'disclaimer': DISCLAIMER}, 200

    @bp.post('/reset')
    @guard
    def reset(rid):
        active_store, storage_options = selected_store()
        body = _body({'conversation_id', 'expected_revision'})
        if set(body) != {'conversation_id', 'expected_revision'}:
            raise ConversationError('invalid_request')
        active_store.reset(_uuid(body['conversation_id']), request.headers.get('X-Conversation-Token', ''),
                    _revision(body['expected_revision']), **storage_options)
        return {**AgentMessage(rid, 'coordinator', 'ok', version='chat-v1',
                    payload={'reset': True}).to_dict(), 'disclaimer': DISCLAIMER}, 200

    return bp, {'store': store, 'llm': llm, 'coordinator': coordinator,
                'history_store': history_store, 'history_repository': repository}
