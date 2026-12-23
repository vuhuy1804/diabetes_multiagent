"""LLM boundary: Gemini Developer API, structured JSON, no tools/retries/fallback.

Không khởi tạo SDK/network khi import. Không ghi payload/exception vào log.
Coordinator dùng cùng TurnBudget cho plan và response trong một turn chat.
"""
from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass, field
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
import json
import math
import os
import re
from threading import BoundedSemaphore, Lock
from time import monotonic
from typing import Any, Mapping, Protocol


class LLMError(ValueError):
    def __init__(self, code: str, *, diagnostics: dict[str, Any] | None = None):
        self.code = code
        self.diagnostics = _safe_diagnostics(diagnostics or {})
        super().__init__(code)


def _safe_diagnostics(data: dict[str, Any]) -> dict[str, Any]:
    enums = {
        'exception_class': {'APIError', 'ClientError', 'ServerError', 'TimeoutException',
            'ReadTimeout', 'ConnectTimeout', 'WriteTimeout', 'PoolTimeout', 'ConnectError',
            'ReadError', 'WriteError', 'RemoteProtocolError', 'TransportError',
            'ValidationError', 'UnexpectedProviderError'},
        'provider_status': {'INVALID_ARGUMENT', 'UNAUTHENTICATED', 'PERMISSION_DENIED',
            'NOT_FOUND', 'RESOURCE_EXHAUSTED', 'UNAVAILABLE', 'INTERNAL', 'DEADLINE_EXCEEDED',
            'FAILED_PRECONDITION', 'CANCELLED', 'UNKNOWN', 'OUT_OF_RANGE', 'ABORTED',
            'DATA_LOSS', 'ALREADY_EXISTS', 'UNIMPLEMENTED'},
        'provider_reason': {'API_KEY_INVALID', 'API_KEY_EXPIRED', 'API_KEY_SERVICE_BLOCKED',
            'SERVICE_DISABLED', 'BILLING_DISABLED', 'BILLING_NOT_ENABLED',
            'BILLING_ACCOUNT_REQUIRED', 'RATE_LIMIT_EXCEEDED', 'QUOTA_EXCEEDED', 'MODEL_NOT_FOUND'},
        'normalized_category': {'authentication_error', 'model_unavailable', 'rate_limited',
            'quota_exhausted', 'timeout', 'network_error', 'invalid_request',
            'service_unavailable', 'sdk_error', 'unexpected_provider_error'},
    }
    result = {}
    for key, allowed in enums.items():
        value = data.get(key)
        if value is None or isinstance(value, str) and value in allowed:
            result[key] = value
    code = data.get('http_status')
    if code is None or type(code) is int and 100 <= code <= 599:
        result['http_status'] = code
    seconds = data.get('retry_after_seconds')
    if (seconds is None or type(seconds) in (int, float)
            and math.isfinite(seconds) and 0 <= seconds <= 86400):
        result['retry_after_seconds'] = seconds
    return result if data else {}


def provider_diagnostics(exc: Exception, public_code: str) -> dict[str, Any]:
    """Chỉ metadata đã lọc; không str(exc), body, URL, full headers hoặc request ID."""
    known_classes = {'APIError', 'ClientError', 'ServerError', 'TimeoutException',
        'ReadTimeout', 'ConnectTimeout', 'WriteTimeout', 'PoolTimeout', 'ConnectError',
        'ReadError', 'WriteError', 'RemoteProtocolError', 'TransportError', 'ValidationError'}
    kind = type(exc).__name__
    code = getattr(exc, 'code', None)
    response = getattr(exc, 'response', None)
    if type(code) is not int or not 100 <= code <= 599:
        code = getattr(response, 'status_code', None)
    http_status = code if type(code) is int and 100 <= code <= 599 else None
    statuses = {'INVALID_ARGUMENT', 'UNAUTHENTICATED', 'PERMISSION_DENIED', 'NOT_FOUND',
        'RESOURCE_EXHAUSTED', 'UNAVAILABLE', 'INTERNAL', 'DEADLINE_EXCEEDED',
        'FAILED_PRECONDITION', 'CANCELLED', 'UNKNOWN', 'OUT_OF_RANGE', 'ABORTED',
        'DATA_LOSS', 'ALREADY_EXISTS', 'UNIMPLEMENTED'}
    status = getattr(exc, 'status', None)
    status = status if isinstance(status, str) and status in statuses else None
    details = getattr(exc, 'details', None)
    allowed_reasons = {'API_KEY_INVALID', 'API_KEY_EXPIRED', 'API_KEY_SERVICE_BLOCKED',
        'SERVICE_DISABLED', 'BILLING_DISABLED', 'BILLING_NOT_ENABLED', 'BILLING_ACCOUNT_REQUIRED',
        'RATE_LIMIT_EXCEEDED', 'QUOTA_EXCEEDED', 'MODEL_NOT_FOUND'}
    reason = None
    if isinstance(details, dict):
        error = details.get('error', details)
        if isinstance(error, dict):
            for item in error.get('details', []) if isinstance(error.get('details', []), list) else []:
                if isinstance(item, dict) and item.get('reason') in allowed_reasons:
                    reason = item['reason']
                    break
    retry_after = None
    headers = getattr(response, 'headers', None)
    if headers is not None:
        raw_retry = headers.get('Retry-After')
        if isinstance(raw_retry, str) and len(raw_retry) <= 100:
            try:
                if re.fullmatch(r'\d+(?:\.\d+)?', raw_retry):
                    seconds = float(raw_retry)
                else:
                    date = parsedate_to_datetime(raw_retry)
                    if date.tzinfo is None:
                        date = date.replace(tzinfo=timezone.utc)
                    seconds = max(0.0, (date - datetime.now(timezone.utc)).total_seconds())
                if math.isfinite(seconds) and 0 <= seconds <= 86400:
                    retry_after = seconds
            except (TypeError, ValueError, OverflowError):
                pass
    category = public_code
    if public_code == 'provider_unavailable':
        if http_status in (400, 405, 409, 412, 422):
            category = 'invalid_request'
        elif http_status is not None and http_status >= 500:
            category = 'service_unavailable'
        elif kind == 'ValidationError':
            category = 'sdk_error'
        else:
            category = 'unexpected_provider_error'
    return {'exception_class': kind if kind in known_classes else 'UnexpectedProviderError',
            'http_status': http_status, 'provider_status': status, 'provider_reason': reason,
            'normalized_category': category, 'retry_after_seconds': retry_after}


def encode_json(value: Any) -> str:
    try:
        return json.dumps(value, ensure_ascii=False, allow_nan=False, separators=(',', ':'))
    except (ValueError, TypeError, RecursionError, UnicodeError):
        raise LLMError('invalid_request') from None


@dataclass(frozen=True, repr=False)
class LLMSettings:
    enabled: bool = False
    provider: str = 'gemini'
    model: str = 'gemini-2.5-flash-lite'
    api_key: str = ''
    timeout_seconds: float = 12.0
    max_calls_per_turn: int = 2
    max_input_tokens: int = 6000
    max_output_tokens: int = 1400
    max_retries: int = 0

    def __post_init__(self):
        if (type(self.enabled) is not bool or self.provider != 'gemini'
                or not isinstance(self.model, str) or not self.model
                or not isinstance(self.api_key, str)
                or isinstance(self.timeout_seconds, bool)
                or not isinstance(self.timeout_seconds, (int, float))
                or not math.isfinite(self.timeout_seconds) or not 0 < self.timeout_seconds <= 40
                or type(self.max_retries) is not int or self.max_retries != 0
                or any(type(v) is not int or not 1 <= v <= cap for v, cap in (
                    (self.max_calls_per_turn, 2), (self.max_input_tokens, 6000),
                    (self.max_output_tokens, 1400)))):
            raise LLMError('invalid_configuration')

    @classmethod
    def from_env(cls, env: Mapping[str, str] | None = None) -> 'LLMSettings':
        values = os.environ if env is None else env
        try:
            flag = values.get('LLM_ENABLED', 'false').strip().lower()
            if flag not in ('true', 'false'):
                raise ValueError()
            return cls(
                enabled=flag == 'true', provider=values.get('LLM_PROVIDER', 'gemini'),
                model=values.get('LLM_MODEL', 'gemini-2.5-flash-lite'),
                api_key=values.get('GEMINI_API_KEY', ''),
                timeout_seconds=float(values.get('LLM_TIMEOUT_SECONDS', '12')),
                max_calls_per_turn=int(values.get('LLM_MAX_CALLS_PER_TURN', '2')),
                max_input_tokens=int(values.get('LLM_MAX_INPUT_TOKENS', '6000')),
                max_output_tokens=int(values.get('LLM_MAX_OUTPUT_TOKENS', '1400')),
                max_retries=int(values.get('LLM_MAX_RETRIES', '0')),
            )
        except (TypeError, ValueError):
            raise LLMError('invalid_configuration') from None


@dataclass(repr=False)
class TurnBudget:
    max_calls: int = 2
    max_input: int = 6000
    max_output: int = 1400
    calls: int = field(default=0, init=False)
    input_reserved: int = field(default=0, init=False)
    output_reserved: int = field(default=0, init=False)
    input_used: int = field(default=0, init=False)
    output_used: int = field(default=0, init=False)
    blocked: bool = field(default=False, init=False)
    _lock: Any = field(default_factory=Lock, init=False)

    def __post_init__(self):
        if any(type(v) is not int or not 1 <= v <= cap for v, cap in (
                (self.max_calls, 2), (self.max_input, 6000), (self.max_output, 1400))):
            raise LLMError('invalid_budget')

    def reserve(self, inputs: int, outputs: int):
        with self._lock:
            if (self.blocked or type(inputs) is not int or inputs < 1
                    or type(outputs) is not int or outputs < 1
                    or self.calls >= self.max_calls
                    or self.input_reserved + inputs > self.max_input
                    or self.output_reserved + outputs > self.max_output):
                raise LLMError('token_budget_exceeded')
            self.calls += 1
            self.input_reserved += inputs
            self.output_reserved += outputs

    def record(self, inputs: int, outputs: int, *, reserved_input: int, reserved_output: int):
        with self._lock:
            self.input_used += inputs
            self.output_used += outputs
            if inputs > reserved_input or outputs > reserved_output:
                self.blocked = True
                raise LLMError('response_limit_exceeded')


@dataclass(frozen=True, repr=False)
class LLMRequest:
    system: str
    data: str  # JSON data, never instruction roles supplied by client.


@dataclass(frozen=True, repr=False)
class ProviderResponse:
    text: str
    input_tokens: int
    output_tokens: int  # candidate + thinking, not merely visible text.


@dataclass(frozen=True, repr=False)
class LLMResult:
    output: dict[str, Any]
    input_tokens: int
    output_tokens: int
    latency_ms: float
    provider: str
    model: str


def input_reservation(request: LLMRequest, schema: dict[str, Any]) -> int:
    # Conservative local admission units, NOT an exact Gemini tokenizer.
    # Provider preflight below additionally counts serialized request remotely.
    return len(encode_json({'system': request.system, 'data': request.data,
                            'schema': schema}).encode('utf-8')) + 256


class LLMTransport(Protocol):
    def generate(self, request: LLMRequest, schema: dict[str, Any], *,
                 model: str, max_output: int, max_input: int) -> ProviderResponse: ...


def _validator(schema: dict[str, Any]):
    from jsonschema import Draft202012Validator
    # Schemas are server owned. Never resolve remote references at validation time.
    def check(node):
        if isinstance(node, dict):
            if any(k in node for k in ('$ref', '$dynamicRef', '$id')):
                raise LLMError('invalid_schema')
            for value in node.values():
                check(value)
        elif isinstance(node, list):
            for value in node:
                check(value)
    try:
        if not isinstance(schema, dict) or schema.get('type') != 'object':
            raise LLMError('invalid_schema')
        check(schema)
        Draft202012Validator.check_schema(schema)
        return Draft202012Validator(schema)
    except LLMError:
        raise
    except Exception:
        raise LLMError('invalid_schema') from None


class LLMService:
    def __init__(self, settings: LLMSettings | None = None,
                 transport: LLMTransport | None = None, *, clock=monotonic):
        self.settings = settings or LLMSettings()
        self._transport = transport
        self._clock = clock
        self._inflight = BoundedSemaphore(4)

    def new_turn_budget(self) -> TurnBudget:
        return TurnBudget(self.settings.max_calls_per_turn,
                          self.settings.max_input_tokens, self.settings.max_output_tokens)

    def generate(self, request: LLMRequest, schema: dict[str, Any], *, budget: TurnBudget,
                 max_output: int, consent: Mapping[str, str] | None = None) -> LLMResult:
        from conversation.diagnostics import observe
        cfg = self.settings
        if not cfg.enabled:
            raise LLMError('not_configured')
        if not cfg.api_key.strip():
            raise LLMError('missing_api_key')
        # Allowlist is provider configuration, separate from agent business logic.
        if cfg.model not in GEMINI_FREE_MODELS:
            raise LLMError('model_not_allowed')
        if consent != {'provider': cfg.provider, 'model': cfg.model, 'data_policy': 'synthetic_only'}:
            raise LLMError('consent_required')
        if (not isinstance(request, LLMRequest) or not isinstance(request.system, str)
                or not request.system.strip() or not isinstance(request.data, str)
                or len(request.data.encode('utf-8')) > 32 * 1024
                or len(request.system.encode('utf-8')) > 8 * 1024):
            raise LLMError('invalid_request')
        schema = deepcopy(schema)
        validator = _validator(schema)
        try:
            json.loads(request.data, parse_constant=lambda _: (_ for _ in ()).throw(ValueError()))
        except (ValueError, TypeError, RecursionError):
            raise LLMError('invalid_request') from None
        reserved = input_reservation(request, schema)
        # Both caller's turn budget and service configuration must be respected.
        if (budget.max_calls > cfg.max_calls_per_turn or budget.max_input > cfg.max_input_tokens
                or budget.max_output > cfg.max_output_tokens):
            raise LLMError('invalid_budget')
        if not self._inflight.acquire(blocking=False):
            raise LLMError('provider_busy')
        try:
            budget.reserve(reserved, max_output)
            start = self._clock()
            try:
                transport = self._transport or GeminiProvider(cfg)
            except Exception:
                raise LLMError('adapter_initialization_failed') from None
            try:
                reply = transport.generate(request, schema, model=cfg.model,
                                           max_output=max_output, max_input=reserved)
            except LLMError as exc:
                observe(stage='provider', outcome='rejected', reason=exc.code, diagnostics=exc.diagnostics)
                raise
            except Exception as exc:
                raise LLMError('provider_unavailable',
                               diagnostics=provider_diagnostics(exc, 'provider_unavailable')) from None
            if (not isinstance(reply, ProviderResponse)
                    or type(reply.input_tokens) is not int or reply.input_tokens < 0
                    or type(reply.output_tokens) is not int or reply.output_tokens < 0):
                budget.blocked = True
                raise LLMError('invalid_provider_response')
            budget.record(reply.input_tokens, reply.output_tokens,
                          reserved_input=reserved, reserved_output=max_output)
            if not isinstance(reply.text, str) or len(reply.text.encode('utf-8')) > 16 * 1024:
                raise LLMError('response_limit_exceeded')
            try:
                def unique_object(pairs):
                    result = {}
                    for key, value in pairs:
                        if key in result:
                            raise ValueError()
                        result[key] = value
                    return result
                output = json.loads(reply.text, object_pairs_hook=unique_object,
                                    parse_constant=lambda _: (_ for _ in ()).throw(ValueError()))
                if not validator.is_valid(output):
                    raise ValueError()
            except (TypeError, ValueError, RecursionError):
                observe(stage='structured_output', outcome='rejected', reason='invalid_structured_output', candidate_text=reply.text)
                raise LLMError('invalid_structured_output') from None
            observe(stage='structured_output', outcome='accepted', reason='schema_valid')
            return LLMResult(output, reply.input_tokens, reply.output_tokens,
                             round((self._clock() - start) * 1000, 3), cfg.provider, cfg.model)
        finally:
            self._inflight.release()


# Verified Free Tier + structured output in official model/pricing docs 2026-12-23.
# 2.5 access may be limited to existing users. No automatic model fallback.
GEMINI_FREE_MODELS = frozenset({'gemini-2.5-flash-lite', 'gemini-3.5-flash-lite'})


class GeminiProvider:
    def __init__(self, settings: LLMSettings, *, client_factory=None):
        self._settings = settings
        self._client_factory = client_factory

    def generate(self, request: LLMRequest, schema: dict[str, Any], *,
                 model: str, max_output: int, max_input: int) -> ProviderResponse:
        try:
            from google import genai
            from google.genai import types
            import httpx
        except ImportError:
            raise LLMError('sdk_unavailable') from None

        if (model != self._settings.model or model not in GEMINI_FREE_MODELS
                or not self._settings.enabled or not self._settings.api_key.strip()):
            raise LLMError('invalid_configuration')
        # Explicit backend/endpoint prevents ambient Vertex/paid project routing.
        options = types.HttpOptions(
            api_version='v1beta', base_url='https://generativelanguage.googleapis.com',
            timeout=int(self._settings.timeout_seconds * 1000),
            retry_options=types.HttpRetryOptions(attempts=1),
        )
        factory = self._client_factory or genai.Client
        client = None
        try:
            client = factory(api_key=self._settings.api_key, vertexai=False, http_options=options)
            # No extra generative call: count_tokens is a separate, non-generative
            # preflight. Reserve schema/framing too; do not use chars/4 as a hard cap.
            serialized = encode_json({'system': request.system, 'data': request.data, 'schema': schema})
            count = client.models.count_tokens(model=model, contents=serialized).total_tokens
            schema_allowance = len(encode_json(schema).encode('utf-8')) + 256
            if type(count) is not int or count < 0 or count + schema_allowance > max_input:
                raise LLMError('token_budget_exceeded')
            config = types.GenerateContentConfig(
                system_instruction=request.system,
                response_mime_type='application/json', response_json_schema=schema,
                max_output_tokens=max_output, candidate_count=1, tools=[],
                automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
                # 2.5 Flash-Lite supports disabling thinking. Newer models use
                # model defaults; usage includes thought tokens and maxOutputTokens.
                thinking_config=(types.ThinkingConfig(thinking_budget=0)
                                 if model == 'gemini-2.5-flash-lite' else None),
            )
            response = client.models.generate_content(model=model, contents=request.data, config=config)
            feedback = response.prompt_feedback
            if feedback and feedback.block_reason and str(feedback.block_reason) not in (
                    'BLOCK_REASON_UNSPECIFIED', 'BlockedReason.BLOCK_REASON_UNSPECIFIED'):
                raise LLMError('safety_block')
            if not response.candidates or len(response.candidates) != 1:
                raise LLMError('invalid_provider_response')
            candidate = response.candidates[0]
            finish = getattr(candidate.finish_reason, 'value', candidate.finish_reason)
            if finish == 'MAX_TOKENS':
                raise LLMError('response_limit_exceeded')
            if finish in ('SAFETY', 'RECITATION', 'BLOCKLIST', 'PROHIBITED_CONTENT', 'SPII'):
                raise LLMError('safety_block')
            if finish != 'STOP' or not candidate.content or not candidate.content.parts:
                raise LLMError('invalid_provider_response')
            texts = []
            for part in candidate.content.parts:
                if part.thought:
                    continue
                if not isinstance(part.text, str):
                    raise LLMError('invalid_provider_response')
                texts.append(part.text)
            usage = response.usage_metadata
            if (not usage or type(usage.prompt_token_count) is not int
                    or type(usage.candidates_token_count) is not int
                    or usage.prompt_token_count < 0 or usage.candidates_token_count < 0
                    or (usage.thoughts_token_count is not None
                        and (type(usage.thoughts_token_count) is not int or usage.thoughts_token_count < 0))):
                raise LLMError('invalid_provider_response')
            return ProviderResponse(''.join(texts), usage.prompt_token_count,
                                    usage.candidates_token_count + (usage.thoughts_token_count or 0))
        except LLMError:
            raise
        except httpx.TimeoutException as exc:
            raise LLMError('timeout', diagnostics=provider_diagnostics(exc, 'timeout')) from None
        except httpx.TransportError as exc:
            raise LLMError('network_error', diagnostics=provider_diagnostics(exc, 'network_error')) from None
        except genai.errors.APIError as exc:
            code = exc.code
            details = getattr(exc, 'details', {}) or {}
            # Inspect only to classify; never return or log provider strings.
            info = json.dumps(details, default=lambda _: '', ensure_ascii=True).lower()
            if code in (401, 403):
                error = 'authentication_error'
            elif code == 400 and any(x in info for x in ('api_key', 'api key')):
                error = 'authentication_error'
            elif code == 404:
                error = 'model_unavailable'
            elif code == 429:
                error = ('quota_exhausted' if any(x in info for x in
                         ('perday', 'per_day', 'daily', 'quota_exhausted', 'quota_exceeded')) else 'rate_limited')
            elif code in (408, 504):
                error = 'timeout'
            else:
                error = 'provider_unavailable'
            raise LLMError(error, diagnostics=provider_diagnostics(exc, error)) from None
        except Exception as exc:
            raise LLMError('provider_unavailable',
                           diagnostics=provider_diagnostics(exc, 'provider_unavailable')) from None
        finally:
            if client is not None:
                try:
                    client.close()
                except Exception:
                    pass  # Cleanup must not leak secrets or replace the real error.
