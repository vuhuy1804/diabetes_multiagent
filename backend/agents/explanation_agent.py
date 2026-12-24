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
        from conversation.guidance import (questions, local_guidance, needs_action, has_action,
            clinical_turn, clinical_fallback, complete_clinical)
        from services.knowledge_service import normalize
        from conversation.diagnostics import observe
        from conversation.safety import cloud_allowed, contains_pii
        from services.llm_service import LLMError
        from conversation.composition import plan_response, compose_response
        response_plan = plan_response(state, message, intent, safety=safety_template, agent_text=agent_text)
        warnings = list(warnings or [])
        method = 'safety_template' if safety_template else 'deterministic_fallback'
        segments = ([{'kind': 'kg', 'text': ev['excerpt'], 'support_ids': [ev['fact_id']]}
                     for ev in evidence] if evidence else [])
        if agent_text:
            segments.insert(0, {'kind': 'agent_result', 'text': agent_text, 'support_ids': ['agent_results']})
        if not segments:
            segments = [{'kind': 'limitation', 'text': fallback_text, 'support_ids': []}]
        clinical = clinical_turn(state, intent)
        if clinical:
            segments = clinical_fallback(state, message, evidence, knowledge_status)
            fallback_text = '\n\n'.join(seg['text'] for seg in segments)
        truncated = state.history_truncated
        llm_segments = []
        fallback_segments = deepcopy(segments)
        trusted_segments = deepcopy(segments)
        fallback_evidence = evidence
        if allow_llm and not safety_template:
            try:
                if self.llm_service is None:
                    raise LLMError('llm_service_unavailable')
                if not getattr(getattr(self.llm_service, 'settings', None), 'enabled', True):
                    raise LLMError('not_configured')
                if state.ai_mode_disabled:
                    raise LLMError('ai_disabled')
                if not cloud_allowed(state, message):
                    raise LLMError('privacy_guard' if contains_pii(message) else 'consent_required')
                safe = deepcopy(state)
                from conversation.privacy import safe_history, permission
                safe.history = safe_history(safe)
                safe.patient.notes = [n for n in safe.patient.notes if not contains_pii(n['text'])]
                built = ContextBuilder().build(safe, message, RESPONSE_SCHEMA, intent=intent,
                    evidence=evidence, agent_results=agent_results,
                    response_guidance={'knowledge_status': knowledge_status, 'agent_summary': agent_text,
                        'questions': questions(state),
                        'plan': response_plan.prompt_hint()},
                    max_input_tokens=min(4000, budget.max_input - budget.input_reserved))
                sent_ids = {ev['support_id'] for ev in json.loads(built.request.data)['evidence']}
                observe(stage='context', input_reserved=built.input_reservation, history_truncated=built.history_truncated,
                        selected_ids=sorted(sent_ids), budget=built.metrics)
                sent = [ev for ev in evidence if ev['fact_id'] in sent_ids]
                if evidence and not sent:
                    raise ConversationError('context_budget_exceeded')
                result = self.llm_service.generate(built.request, RESPONSE_SCHEMA, budget=budget,
                    max_output=min(1000, budget.max_output - budget.output_reserved), consent=permission(state))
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
                llm_segments = accepted[:]
                restored_knowledge = False
                knowledge_response = intent == 'KNOWLEDGE_QUERY' or (intent in ('FOLLOW_UP', 'CLARIFICATION') and state.objective is None and not agent_text)
                if knowledge_response and sent:
                    supported = [seg for seg in segments if seg['kind'] == 'kg' and not seg['text'].strip().endswith('?')]
                    from services.knowledge_service import normalize
                    comparison = any(term in normalize(message) for term in ('so sanh', 'khac gi', 'khac nhau'))
                    covered = {ref for seg in supported for ref in seg['support_ids']}
                    if not supported or (comparison and not {ev['fact_id'] for ev in sent}.issubset(covered)):
                        segments = [{'kind': 'kg', 'text': ev['excerpt'], 'support_ids': [ev['fact_id']]} for ev in sent]
                        restored_knowledge = True
                        warnings.append('knowledge_answer_restored')
                        observe(stage='completeness', outcome='supplemented', reason='missing_grounded_knowledge_answer')
                elif knowledge_response and all(segment['text'].strip().endswith('?') for segment in segments):
                    raise ConversationError('knowledge_answer_incomplete')
                if knowledge_response:
                    from conversation.intent_router import comparison_targets
                    import re
                    targets, patterns = comparison_targets(state, message)
                    compare = any(term in normalize(message) for term in ('so sanh', 'khac gi', 'khac nhau'))
                    if compare and len(targets) > 1 and not all(re.search(patterns[key], normalize(' '.join(seg['text'] for seg in segments))) for key in targets):
                        if not sent:
                            raise ConversationError('knowledge_answer_incomplete')
                        segments = [{'kind': 'kg', 'text': ev['excerpt'], 'support_ids': [ev['fact_id']]} for ev in sent]
                        segments.append({'kind': 'limitation', 'text': 'Knowledge Graph chưa có đủ bằng chứng để so sánh đầy đủ các khái niệm được hỏi.', 'support_ids': []})
                        trusted_segments.append(deepcopy(segments[-1]))
                        warnings.append('knowledge_comparison_partial')
                        restored_knowledge = True
                if rejected:
                    warnings.append('generation_filtered')
                if clinical:
                    required = clinical_fallback(state, message, sent, knowledge_status)
                    trusted_segments = deepcopy(required)
                    completed = complete_clinical(segments, required, state)
                    if completed != segments:
                        segments = completed
                        warnings.append('response_completed_by_server')
                        observe(stage='completeness', outcome='supplemented', reason='missing_required_answer')
                questions_only = all(seg['text'].strip().endswith('?') and not any(mark in seg['text'] for mark in ('. ', '! ')) for seg in segments)
                incomplete = needs_action(state, message, intent) and not has_action('\n'.join(seg['text'] for seg in segments))
                if not clinical and (incomplete or (state.objective == 'screening_guidance' and intent == 'PROVIDE_INFORMATION' and questions_only)):
                    segments.append({'kind': 'limitation', 'text': local_guidance(state, synthesis=True), 'support_ids': []})
                    warnings.append('response_completed_by_server')
                    observe(stage='completeness', outcome='supplemented', reason='missing_action_guidance' if incomplete else 'questions_without_context_response')
                # Server result summary remains mandatory, even if model omitted it.
                if agent_text and not any(seg['kind'] == 'agent_result' for seg in segments):
                    segments.insert(0, {'kind': 'agent_result', 'text': agent_text, 'support_ids': ['agent_results']})
                evidence, method = sent, 'deterministic_fallback' if restored_knowledge else 'llm'
                if restored_knowledge:
                    llm_segments = []
                truncated = truncated or built.history_truncated
            except Exception as exc:
                segments = fallback_segments
                trusted_segments = deepcopy(fallback_segments)
                llm_segments = []
                evidence, method = fallback_evidence, 'deterministic_fallback'
                warnings.append(exc.code if isinstance(exc, (LLMError, ConversationError)) else 'grounding_validation_failed')
                observe(stage='generation_failure', outcome='rejected',
                        reason=exc.code if isinstance(exc, (LLMError, ConversationError)) else 'grounding_validation_failed',
                        diagnostics=exc.diagnostics if isinstance(exc, LLMError) else {})
        if any(seg['kind'] == 'general' and not seg['text'].strip().endswith('?') for seg in segments) and not clinical and not safety_template:
            segments.append({'kind': 'limitation', 'text': 'Phần thông tin chung này chưa được Knowledge Graph hỗ trợ.', 'support_ids': []})
            trusted_segments.append(deepcopy(segments[-1]))
        try:
            composed = compose_response(segments, llm_segments, trusted_segments, state=state, plan=response_plan,
                evidence=evidence, agent_text=agent_text, fallback_text=fallback_text)
        except ValueError as exc:
            warnings.append('composition_validation_failed')
            observe(stage='composition', outcome='rejected', reason=str(exc))
            composed = compose_response(fallback_segments, [], fallback_segments, state=state, plan=response_plan,
                evidence=fallback_evidence, agent_text=agent_text, fallback_text=fallback_text)
            evidence, method = fallback_evidence, 'safety_template' if safety_template else 'deterministic_fallback'
        segments = composed.segments
        retained_llm = composed.origins.count('validated_llm')
        if method == 'llm' and not retained_llm:
            method = 'deterministic_fallback'
        kinds = {seg['kind'] for seg in segments}
        grounded = ('mixed' if ('kg' in kinds and ('agent_result' in kinds or 'limitation' in kinds)) or
                    ('general' in kinds and ('kg' in kinds or 'agent_result' in kinds)) else
                    'grounded_kg' if 'kg' in kinds else 'grounded_agent_results'
                    if 'agent_result' in kinds else 'general_unverified' if 'general' in kinds else 'none')
        observe(stage='composition', outcome='accepted', reason='validated_order_and_bounded_deduplication')
        observe(stage='final', outcome='accepted', method=method, text=composed.answer,
                used_ids=[item['fact_id'] for item in sources_for(evidence, segments)])
        return AgentMessage(request_id, 'explanation', 'ok', version='explanation-chat-v1', evidence=evidence,
            payload={'answer': composed.answer, 'segments': segments,
                'sources': sources_for(evidence, segments), 'grounding_status': grounded,
                'knowledge_status': knowledge_status, 'availability_status': 'degraded' if warnings else 'ready',
                'generation_method': method, 'warnings': list(dict.fromkeys(warnings)),
                'content_origin': {'validated_llm_segments': retained_llm,
                                   'server_segments': len(segments) - retained_llm},
                'segment_origins': composed.origins,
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
