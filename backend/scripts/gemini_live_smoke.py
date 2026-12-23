"""Smoke opt-in qua LLMService/GeminiProvider; tối đa 3 generation, không retry.

Chỉ mẫu giả lập cố định. JSON evidence chỉ lưu metadata whitelist, không key,
prompt, answer hay raw exception. --live cần quyền gọi API của người dùng.
"""
from __future__ import annotations

import argparse
import hashlib
from dataclasses import replace
from datetime import datetime, timezone
from importlib.metadata import version
import json
import logging
from pathlib import Path
import re
import sys
from time import perf_counter
from uuid import uuid4

BACKEND = Path(__file__).resolve().parents[1]
ROOT = BACKEND.parent
sys.path.insert(0, str(BACKEND))

from conversation.context_builder import ContextBuilder
from conversation.contracts import ConversationState, Message
from services.llm_service import (
    GEMINI_FREE_MODELS, GeminiProvider, LLMError, LLMRequest, LLMService,
    LLMSettings, encode_json, provider_diagnostics,
)


SCHEMA = {'type': 'object', 'properties': {
    'answer': {'type': 'string', 'minLength': 1, 'maxLength': 2000},
    'language': {'type': 'string', 'enum': ['vi']},
}, 'required': ['answer', 'language'], 'additionalProperties': False}


def prepare_cases():
    instruction = (
        'Trả lời tiếng Việt ngắn gọn, tối đa 100 từ, bằng JSON theo schema. '
        'Đây là smoke test với dữ liệu giả lập. Không chẩn đoán, không tạo '
        'prediction/evidence/nguồn hoặc URL. Không lặp lại câu hỏi.'
    )
    state = ConversationState(str(uuid4()), 0, 0)
    subject = state.patient.subject_id
    state.history = [
        Message(str(uuid4()), 'user', 'HbA1c là gì?', subject),
        Message(str(uuid4()), 'assistant',
                'HbA1c phản ánh mức đường huyết trung bình trong khoảng 2–3 tháng gần đây.', subject),
    ]
    built = ContextBuilder().build(state,
        'Vậy chỉ số này có ý nghĩa gì khi sàng lọc tiểu đường? Giải thích ngắn gọn, tối đa 100 từ.',
        SCHEMA, intent='FOLLOW_UP')
    return [
        ('basic_connectivity', LLMRequest(instruction,
            encode_json({'message': 'Chào GlycoMAS. Hãy xác nhận đã nhận mẫu kiểm thử giả lập.'}))),
        ('structured_vietnamese', LLMRequest(instruction, encode_json({'message':
            'Có thể giải thích HbA1c là gì bằng ngôn ngữ đơn giản cho người chưa có kiến thức y khoa không?'}))),
        ('context_follow_up', built.request),
    ]


def new_report(settings, *, round_two=False):
    return {
        'checked_at_utc': datetime.now(timezone.utc).isoformat(),
        'model': settings.model, 'python': sys.version.split()[0],
        'google_genai': version('google-genai'), 'jsonschema': version('jsonschema'),
        'api_key_configured': bool(settings.api_key.strip()),
        'llm_enabled_original': settings.enabled,
        'timeout_seconds': settings.timeout_seconds,
        'limits': {'calls_per_turn': settings.max_calls_per_turn,
                   'input_tokens': settings.max_input_tokens,
                   'output_tokens': settings.max_output_tokens, 'retries': settings.max_retries},
        'round': 2 if round_two else 1,
        'generation_limit': 2 if round_two else 3,
        'count_limit': 2 if round_two else 3,
        'generation_requests': 0, 'generation_successes': 0, 'count_requests': 0,
        'free_tier_verified': False, 'tests': [],
    }


def safe_usage(response):
    usage = response.usage_metadata
    names = {'input_tokens': 'prompt_token_count', 'candidate_tokens': 'candidates_token_count',
             'thinking_tokens': 'thoughts_token_count', 'total_tokens': 'total_token_count'}
    result = {}
    for key, attr in names.items():
        value = getattr(usage, attr, None)
        result[key] = value if type(value) is int and value >= 0 else None
    model_version = getattr(response, 'model_version', None)
    result['model_version'] = (model_version if isinstance(model_version, str)
        and re.fullmatch(r'[a-zA-Z0-9_.-]{1,120}', model_version) else None)
    return result


def observed_factory(report, row, persist, *, factory=None):
    """Quan sát SDK metadata, không thay generation của GeminiProvider."""
    from google import genai
    def record_error(exc):
        data = provider_diagnostics(exc, 'provider_unavailable')
        row['diagnostics'] = data
        row['provider_http_status'] = data['http_status']
        row['provider_exception_kind'] = data['exception_class']
        persist()

    def create(**kwargs):
        client = (factory or genai.Client)(**kwargs)
        original_count = client.models.count_tokens
        original_generate = client.models.generate_content

        def count(**params):
            if report['count_requests'] >= report.get('count_limit', 3):
                raise LLMError('live_count_limit')
            row['last_phase'] = 'count_tokens'
            report['count_requests'] += 1
            persist()
            try:
                return original_count(**params)
            except Exception as exc:
                record_error(exc)
                raise

        def generate(**params):
            if report['generation_requests'] >= report.get('generation_limit', 3):
                raise LLMError('live_generation_limit')
            row['last_phase'] = 'generation'
            report['generation_requests'] += 1
            # Ghi reservation trước dispatch để lỗi/crash không làm mất số lần gọi.
            persist()
            try:
                response = original_generate(**params)
            except Exception as exc:
                record_error(exc)
                raise
            row.update(safe_usage(response))
            persist()
            return response

        client.models.count_tokens = count
        client.models.generate_content = generate
        return client
    return create


def run_smoke(settings, report, persist, *, service_factory=LLMService,
              client_factory=None, preview=None, start_index=0, case_names=None):
    active = replace(settings, enabled=True)  # Không đổi os.environ hoặc .env.
    consent = {'provider': active.provider, 'model': active.model, 'data_policy': 'synthetic_only'}
    stopped = False
    cases = prepare_cases()[start_index:]
    if case_names is not None:
        cases = [(name, req) for name, req in cases if name in case_names]
    if report.get('round') == 2:
        if any(name == 'basic_connectivity' for name, _ in cases):
            raise LLMError('basic_already_verified')
        if any(row['name'] in {name for name, _ in cases} for row in report['tests']):
            raise LLMError('live_case_already_attempted')
        if any(name == 'context_follow_up' for name, _ in cases):
            first = next((row for row in report['tests'] if row['name'] == 'structured_vietnamese'), {})
            if first.get('status') != 'PASS' or first.get('content_review', {}).get('status') != 'PASS':
                raise LLMError('content_review_required')
    for name, request in cases:
        row = {'name': name, 'status': 'BLOCKED', 'model': active.model,
               'schema_valid': None, 'latency_ms': None, 'input_tokens': None,
               'candidate_tokens': None, 'output_tokens': None, 'thinking_tokens': None,
               'total_tokens': None, 'error_type': None}
        report['tests'].append(row)
        if stopped:
            row['error_type'] = 'stopped_after_previous_failure'
            persist()
            continue
        provider = GeminiProvider(active, client_factory=observed_factory(
            report, row, persist, factory=client_factory))
        service = service_factory(active, provider)
        budget = service.new_turn_budget()
        start = perf_counter()
        try:
            result = service.generate(request, SCHEMA, budget=budget,
                max_output=min(1000, active.max_output_tokens), consent=consent)
            row.update(status='PASS', schema_valid=True, input_tokens=result.input_tokens,
                       output_tokens=result.output_tokens, latency_ms=result.latency_ms,
                       budget_input_reserved=budget.input_reserved,
                       budget_output_reserved=budget.output_reserved)
            report['generation_successes'] = report.get('generation_successes', 0) + 1
            answer = result.output['answer']
            row['vietnamese_markers_present'] = bool(re.search(r'[ăâđêôơưĂÂĐÊÔƠƯàáảãạèéẻẽẹ]', answer))
            row['hba1c_topic_present'] = 'hba1c' in answer.casefold()
            row['url_or_citation_marker_present'] = bool(re.search(r'https?://|\[\d+\]', answer))
            if report.get('round') == 2:
                row.update(status='BLOCKED', error_type='content_review_pending',
                           content_review={'status': 'PENDING'})
            # Chỉ preview answer giả lập, không raw prompt/provider payload/key.
            if preview is not None:
                try:
                    preview(name, answer[:1200])
                except Exception:
                    # Console encoding must not invalidate a successful generation.
                    row['preview_unavailable'] = True
        except LLMError as exc:
            row['error_type'] = exc.code
            if exc.diagnostics:
                row['diagnostics'] = dict(exc.diagnostics)
            row['status'] = ('FAIL' if exc.code in ('invalid_structured_output',
                'invalid_provider_response', 'response_limit_exceeded') else 'BLOCKED')
            if exc.code == 'invalid_structured_output':
                row['schema_valid'] = False
            stopped = True  # Không tiếp tục cả khi lỗi có thể retry.
        except Exception:
            row.update(status='FAIL', error_type='smoke_execution_error')
            stopped = True
        finally:
            if row['latency_ms'] is None:
                row['latency_ms'] = round((perf_counter() - start) * 1000, 3)
            persist()
    return 0 if all(row['status'] == 'PASS' for row in report['tests']) else 2


def resume_after_preview_failure(report):
    """Không replay generation đã có response hợp lệ; chỉ phục hồi lỗi preview.

    Mọi provider/validation failure hoặc outcome không rõ đều phải dừng, không
    thuộc đường resume hẹp này.
    """
    rows = report.get('tests', [])
    if (report.get('generation_requests') != 1 or len(rows) != 3
            or rows[0].get('name') != 'basic_connectivity'
            or rows[0].get('error_type') != 'smoke_execution_error'
            or rows[0].get('schema_valid') is not True
            or not all(key in rows[0] for key in (
                'vietnamese_markers_present', 'hba1c_topic_present', 'url_or_citation_marker_present'))
            or any(row.get('error_type') != 'stopped_after_previous_failure' for row in rows[1:])):
        raise LLMError('resume_not_safe')
    report['harness_incident'] = {
        'initial_status': 'FAIL', 'phase': 'preview_after_schema_validation',
        'resolution': 'preserve_successful_response_metadata_and_continue_remaining_two_cases',
        'replayed_generation_requests': 0,
    }
    rows[0].update(status='PASS', error_type=None, preview_unavailable=True)
    report['tests'] = rows[:1]
    return 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--live', action='store_true', help='Chỉ dùng sau quyền gọi API thật')
    parser.add_argument('--model', choices=sorted(GEMINI_FREE_MODELS))
    parser.add_argument('--evidence', type=Path,
                        default=None)
    parser.add_argument('--round-two', action='store_true', help='Evidence riêng, cap 2 generation + 2 count')
    parser.add_argument('--followup-only', action='store_true', help='Phiên được cấp riêng 1 generation + 1 count')
    parser.add_argument('--case', choices=['structured_vietnamese', 'context_follow_up'])
    parser.add_argument('--preview-synthetic-answer', action='store_true')
    parser.add_argument('--resume-preview-failure', action='store_true',
                        help='Chỉ tiếp tục 2 test chưa gọi sau lỗi preview, không retry provider')
    args = parser.parse_args()
    args.evidence = args.evidence or ROOT / ('outputs/gemini_live_smoke_20261223_followup.json'
        if args.followup_only else 'outputs/gemini_live_smoke_20261223_round2.json'
        if args.round_two else 'outputs/gemini_live_smoke_20261223.json')
    if args.followup_only and (args.round_two or args.case or args.resume_preview_failure):
        parser.error('--followup-only không kết hợp mode khác')
    if args.case and not args.round_two:
        parser.error('--case cần --round-two')
    if not args.live:
        print('NOT_RUN: cần --live và quyền gọi API; chưa đọc key/gọi network.')
        return 2
    continue_round_two = args.round_two and args.case == 'context_follow_up'
    if args.round_two and (not args.case or args.resume_preview_failure):
        print('BLOCKED: round two cần --case riêng, không replay/resume preview.')
        return 2
    if args.evidence.exists() and not (args.resume_preview_failure or continue_round_two):
        print('BLOCKED: evidence đã tồn tại; không tự chạy lại hoặc reset giới hạn request.')
        return 2
    from dotenv import load_dotenv
    load_dotenv(ROOT / '.env', override=False)
    try:
        settings = LLMSettings.from_env()
        if args.model:
            settings = replace(settings, model=args.model)
        if not settings.api_key.strip():
            raise LLMError('missing_api_key')
        if settings.model not in GEMINI_FREE_MODELS:
            raise LLMError('model_not_allowed')
    except LLMError as exc:
        print(encode_json({'status': 'BLOCKED', 'error_type': exc.code}))
        return 2
    start_index = 0
    if continue_round_two:
        try:
            report = json.loads(args.evidence.read_text(encoding='utf-8'))
            if (report.get('round') != 2 or report.get('model') != settings.model
                    or report.get('generation_limit') != 2 or report.get('count_limit') != 2):
                raise LLMError('resume_not_safe')
        except (OSError, ValueError):
            print('BLOCKED: không có ledger round two hợp lệ; không gọi network.')
            return 2
    elif args.resume_preview_failure:
        try:
            report = json.loads(args.evidence.read_text(encoding='utf-8'))
            if report.get('model') != settings.model:
                raise LLMError('resume_not_safe')
            start_index = resume_after_preview_failure(report)
        except (LLMError, OSError, ValueError):
            print('BLOCKED: resume không an toàn, không gọi network.')
            return 2
    else:
        report = new_report(settings, round_two=args.round_two)
        if args.followup_only:
            previous = ROOT / 'outputs/gemini_live_smoke_20261223_round2.json'
            try:
                data = json.loads(previous.read_text(encoding='utf-8'))
                verified = next(row for row in data['tests'] if row['name'] == 'structured_vietnamese')
                if verified['status'] != 'PASS' or verified['content_review']['status'] != 'PASS':
                    raise ValueError()
            except (OSError, ValueError, KeyError, StopIteration):
                print('BLOCKED: thiếu bằng chứng Structured Outputs/content review PASS.')
                return 2
            report.update(round=3, generation_limit=1, count_limit=1,
                previous_evidence={'path': str(previous.relative_to(ROOT)),
                    'sha256': hashlib.sha256(previous.read_bytes()).hexdigest()})
        if args.round_two:
            previous = ROOT / 'outputs/gemini_live_smoke_20261223.json'
            if previous.exists():
                report['previous_evidence'] = {'path': str(previous.relative_to(ROOT)),
                    'sha256': hashlib.sha256(previous.read_bytes()).hexdigest()}
    args.evidence.parent.mkdir(parents=True, exist_ok=True)
    # Exclusive create prevents accidental parallel invocations with the same ledger.
    if not start_index and not continue_round_two:
        with args.evidence.open('x', encoding='utf-8') as handle:
            json.dump(report, handle, ensure_ascii=False, indent=2)
    def persist():
        args.evidence.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    def preview(name, answer):
        print(json.dumps({'test': name, 'synthetic_answer_preview': answer}, ensure_ascii=True), flush=True)
    # Không để DEBUG config của host dump HTTP headers/content.
    logging.disable(logging.CRITICAL)
    config_path = ROOT / '.env'
    config_before = hashlib.sha256(config_path.read_bytes()).digest() if config_path.exists() else None
    try:
        code = run_smoke(settings, report, persist,
                         preview=preview if args.preview_synthetic_answer else None,
                         start_index=start_index, case_names=['context_follow_up'] if args.followup_only
                         else [args.case] if args.round_two else None)
    except LLMError as exc:
        print(encode_json({'status': 'BLOCKED', 'error_type': exc.code}))
        return 2
    config_after = hashlib.sha256(config_path.read_bytes()).digest() if config_path.exists() else None
    report['config_file_unchanged'] = config_after == config_before
    persist()
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return code


if __name__ == '__main__':
    sys.exit(main())
