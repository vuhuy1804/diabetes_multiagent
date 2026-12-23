"""Phase 6 Explanation Agent: transparent four-section educational report."""
from __future__ import annotations

from typing import Any

from core.contracts import AgentMessage
from explanation.report_builder import ReportInputError, build_report


class ExplanationAgent:
    VERSION = 'explanation-template-v1'

    def __init__(self, llm_service=None):
        self.llm_service = llm_service

    def respond_chat(self, request_id, *, state, message, intent, budget, evidence,
                     knowledge_status, fallback_text, agent_text='', allow_llm=True,
                     warnings=None, agent_results=None, safety_template=False):
        """Generation chat tách report; lọc claim riêng, fallback nếu không còn phần hợp lệ."""
        import json
        from copy import deepcopy
        from jsonschema import Draft202012Validator
        from conversation.context_builder import ContextBuilder
        from conversation.contracts import ConversationError
        from conversation.grounding import RESPONSE_SCHEMA, filter_segments, sources_for
        from conversation.guidance import questions, local_guidance, needs_action, has_action
        from conversation.diagnostics import observe
        from conversation.safety import cloud_allowed, contains_pii
        from services.llm_service import LLMError
        warnings = list(warnings or [])
        method = 'safety_template' if safety_template else 'deterministic_fallback'
        segments = ([{'kind': 'kg', 'text': ev['excerpt'], 'support_ids': [ev['fact_id']]}
                     for ev in evidence] if evidence else [])
        if agent_text:
            segments.insert(0, {'kind': 'agent_result', 'text': agent_text, 'support_ids': ['agent_results']})
        if not segments:
            segments = [{'kind': 'limitation', 'text': fallback_text, 'support_ids': []}]
        if state.objective == 'screening_guidance' and intent in ('PERSONAL_ASSESSMENT', 'PROVIDE_INFORMATION', 'FOLLOW_UP'):
            # Retrieved facts are not automatically an answer to "what next?".
            # Only generated/validated claims may attribute this guidance to KG.
            fallback_text = local_guidance(state, synthesis=True)
            segments = [{'kind': 'limitation', 'text': fallback_text, 'support_ids': []}]
        truncated = state.history_truncated
        if allow_llm and not safety_template:
            try:
                if self.llm_service is None:
                    raise LLMError('not_configured')
                if not cloud_allowed(state, message):
                    raise LLMError('privacy_guard' if contains_pii(message) else 'consent_required')
                safe = deepcopy(state)
                safe.history = [m for m in safe.history if not contains_pii(m.text)]
                safe.patient.notes = [n for n in safe.patient.notes if not contains_pii(n['text'])]
                built = ContextBuilder().build(safe, message, RESPONSE_SCHEMA, intent=intent,
                    evidence=evidence, agent_results=agent_results,
                    response_guidance={'knowledge_status': knowledge_status, 'agent_summary': agent_text,
                        'questions': questions(state),
                        'goal': 'Answer current request; explain new context; ask only missing relevant questions. No repeated acknowledgement. Medical guidance is not model assessment.',
                        'grounding_rule': 'KG: support IDs, preserve meaning/numbers/negation; bounded paraphrase. Patient reports: use validated patient only, not KG. General: no new numeric thresholds or personal diagnosis. Agent results: exact summary.'},
                    max_input_tokens=min(4000, budget.max_input - budget.input_reserved))
                sent_ids = {ev['support_id'] for ev in json.loads(built.request.data)['evidence']}
                observe(stage='context', input_reserved=built.input_reservation, history_truncated=built.history_truncated,
                        selected_ids=sorted(sent_ids))
                sent = [ev for ev in evidence if ev['fact_id'] in sent_ids]
                if evidence and not sent:
                    raise ConversationError('context_budget_exceeded')
                result = self.llm_service.generate(built.request, RESPONSE_SCHEMA, budget=budget,
                    max_output=min(1000, budget.max_output - budget.output_reserved), consent=state.consent)
                if not Draft202012Validator(RESPONSE_SCHEMA).is_valid(result.output):
                    raise LLMError('invalid_structured_output')
                accepted, rejected = filter_segments(result.output, sent, agent_text, fallback_text, state=state)
                if not accepted:
                    raise ConversationError('grounding_validation_failed')
                # A literal echoed local response offers no generated explanation.
                echo = '\n\n'.join(seg['text'] for seg in accepted).strip() == fallback_text.strip()
                if echo and not agent_text and not any(seg['kind'] == 'kg' for seg in accepted):
                    raise ConversationError('template_echo')
                segments = accepted
                if rejected:
                    warnings.append('generation_filtered')
                questions_only = all(seg['text'].strip().endswith('?') and not any(mark in seg['text'] for mark in ('. ', '! ')) for seg in segments)
                incomplete = needs_action(state, message, intent) and not has_action('\n'.join(seg['text'] for seg in segments))
                if incomplete or (state.objective == 'screening_guidance' and intent == 'PROVIDE_INFORMATION' and questions_only):
                    segments.append({'kind': 'limitation', 'text': local_guidance(state, synthesis=True), 'support_ids': []})
                    warnings.append('response_completed_by_server')
                    observe(stage='completeness', outcome='supplemented', reason='missing_action_guidance' if incomplete else 'questions_without_context_response')
                # Server result summary remains mandatory, even if model omitted it.
                if agent_text and not any(seg['kind'] == 'agent_result' for seg in segments):
                    segments.insert(0, {'kind': 'agent_result', 'text': agent_text, 'support_ids': ['agent_results']})
                evidence, method = sent, 'llm'
                truncated = truncated or built.history_truncated
            except Exception as exc:
                warnings.append(exc.code if isinstance(exc, (LLMError, ConversationError)) else 'grounding_validation_failed')
                observe(stage='generation_failure', outcome='rejected',
                        reason=exc.code if isinstance(exc, (LLMError, ConversationError)) else 'grounding_validation_failed',
                        diagnostics=exc.diagnostics if isinstance(exc, LLMError) else {})
        kinds = {seg['kind'] for seg in segments}
        grounded = ('mixed' if ('kg' in kinds and 'agent_result' in kinds) or
                    ('general' in kinds and ('kg' in kinds or 'agent_result' in kinds)) else
                    'grounded_kg' if 'kg' in kinds else 'grounded_agent_results'
                    if 'agent_result' in kinds else 'general_unverified' if 'general' in kinds else 'none')
        if 'general' in kinds:
            segments.append({'kind': 'limitation', 'text': 'Phần thông tin chung này chưa được Knowledge Graph hỗ trợ.', 'support_ids': []})
        observe(stage='final', outcome='accepted', method=method, text='\n\n'.join(seg['text'] for seg in segments),
                used_ids=[item['fact_id'] for item in sources_for(evidence, segments)])
        return AgentMessage(request_id, 'explanation', 'ok', version='explanation-chat-v1', evidence=evidence,
            payload={'answer': '\n\n'.join(seg['text'] for seg in segments), 'segments': segments,
                'sources': sources_for(evidence, segments), 'grounding_status': grounded,
                'knowledge_status': knowledge_status, 'availability_status': 'degraded' if warnings else 'ready',
                'generation_method': method, 'warnings': list(dict.fromkeys(warnings)),
                'history_truncated': truncated})

    def run(self, request_id: str, workflow: Any) -> AgentMessage:
        try:
            if not isinstance(workflow, AgentMessage) or request_id != workflow.request_id:
                raise ReportInputError('Request ID or Coordinator result mismatch')
            report = build_report(workflow)
        except (ReportInputError, ValueError, TypeError):
            return AgentMessage(request_id=request_id, agent='explanation', status='error',
                                payload={'error_type': 'invalid_workflow_for_explanation'},
                                evidence=[], version=self.VERSION,
                                error='Completed, consistent Coordinator result is required.')
        return AgentMessage(request_id=request_id, agent='explanation', status='ok',
                            payload={'report': {k: v for k, v in report.items() if k != 'evidence'},
                                     'report_kind': report['report_kind'], 'generation_method': report['generation_method']},
                            evidence=report['evidence'], version=self.VERSION)
