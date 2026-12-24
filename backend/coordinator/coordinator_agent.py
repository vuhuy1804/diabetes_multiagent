"""Coordinator Agent — Phase 5 of the PTIT hybrid diabetes MAS.

Order (§5 of instructor's PDF): Patient Data -> DL -> Rules -> KG/RAG -> aggregate.
Legacy report/monitoring entrypoints giữ contract; run_chat điều phối hội thoại.

Never silently substitute failed medical components or fabricate predictions.
No user-provided features/question are stored to disk or printed to logs.
"""
from __future__ import annotations

from time import perf_counter
from typing import Any
from uuid import uuid4

from core.contracts import AgentMessage
from services.knowledge_service import KnowledgeQueryError, validate_question


class CoordinatorAgent:
    VERSION = 'coordinator-v1'
    ORDER = ('patient_data', 'dl_prediction', 'rule_based', 'kg_rag')

    def __init__(self, data_agent: Any, dl_agent: Any, rule_agent: Any, kg_agent: Any,
                 explanation_agent: Any = None, chat_llm: Any = None):
        self.explanation_agent = explanation_agent
        self.chat_llm = chat_llm
        self.agents = {
            'patient_data': data_agent,
            'dl_prediction': dl_agent,
            'rule_based': rule_agent,
            'kg_rag': kg_agent,
        }

    @staticmethod
    def _chat_result_summary(results):
        pred, rules = results['dl_prediction']['payload'], results['rule_based']['payload']
        summary = (f"Nhãn dataset: {pred['prediction']}. Score kỹ thuật lớp 1: {pred['model_score_class_1']}. "
            f"Số cờ luật: {rules['triggered_rules_count']}. Score chưa hiệu chuẩn; đây không phải chẩn đoán hoặc xác suất mắc bệnh.")
        flags = rules['flags']
        if flags:
            summary += '\n' + '\n'.join(f"{flag['rule_id']}: {flag['message']}" for flag in flags)
        else:
            summary += '\nKhông có cờ luật không có nghĩa người được hỏi không mắc bệnh.'
        return summary

    def run_chat(self, *, state, request_id, client_message_id, message=None, action=None,
                 now, budget):
        """Một turn trên draft state do ConversationStore giữ lock và commit."""
        from copy import deepcopy
        from conversation.contracts import ConversationError
        from conversation.extraction import extract_patient, subject_reference
        from conversation.grounding import validated_evidence
        from conversation.intent_router import ChatPlan, plan_turn, update_topic, action_guidance
        from conversation.guidance import local_guidance, FEATURE_LABELS
        from conversation.patient_context import (update_features, add_note, switch_subject,
            missing_features, issue_confirmation, consume_confirmation, set_consent, update_observations)
        from conversation.safety import precheck, EMERGENCY, LIMITATION

        trace, evidence, warnings, results = [], [], [], {}
        knowledge = 'skipped'
        agent_text = ''
        text = message or ''
        safety = precheck(text)
        from conversation.privacy import sanitize_message
        from conversation.guidance import symptoms_known
        from services.knowledge_service import normalize
        if any(term in normalize(text) for term in ('benh nhan that', 'du lieu that', 'ho so benh an that')):
            state.privacy_hold = True
        text, privacy_blocked = sanitize_message(state, text, record_display=True) if message else (text, False)
        plan = ChatPlan('CLARIFICATION')
        fallback = 'Bạn muốn tìm hiểu kiến thức tiểu đường hay phân tích dữ liệu mẫu?'
        allow_llm = True
        confirmation_features = None

        if safety:
            plan = ChatPlan('EMERGENCY' if safety == 'EMERGENCY' else 'OUT_OF_SCOPE')
            fallback, allow_llm = (EMERGENCY if safety == 'EMERGENCY' else LIMITATION), False
        elif privacy_blocked:
            warnings.append('privacy_guard')
            fallback, allow_llm = 'Nội dung chứa thông tin riêng tư nên không được gửi ra ngoài. Tin nhắn gốc vẫn được lưu trong lịch sử cục bộ. Chỉ sử dụng dữ liệu giả lập khi trao đổi với AI bên ngoài.', False
            plan = ChatPlan('CLARIFICATION', clarify=True)
        elif action:
            allow_llm = False
            name = action['type']
            if name == 'switch_subject':
                switch_subject(state, 'other')
                fallback = 'Đã chuyển sang người khác và xóa ngữ cảnh bệnh nhân trước. Bạn muốn trao đổi điều gì?'
            elif name == 'set_external_llm_consent':
                state.demo_authorization = None
                state.ai_mode_disabled = False
                set_consent(state, provider=self.chat_llm.settings.provider, model=self.chat_llm.settings.model,
                            granted=action['granted'] and not state.privacy_hold, synthetic_data_only=action['synthetic_data_only'])
                fallback = 'Đã cập nhật lựa chọn xử lý dữ liệu. Dịch vụ Gemini chỉ được dùng với dữ liệu giả lập và consent phù hợp.'
            elif name == 'set_ai_mode':
                state.ai_mode_disabled = not action['enabled']
                grant = {'provider': self.chat_llm.settings.provider, 'model': self.chat_llm.settings.model,
                         'data_policy': 'synthetic_only'}
                state.consent = None
                state.demo_authorization = None
                if action['enabled'] and self.chat_llm.settings.enabled and not state.privacy_hold:
                    if state.demo_mode and state.synthetic_demo:
                        state.demo_authorization = grant
                    else:
                        state.consent = grant
                fallback = ('Hội thoại này chỉ xử lý cục bộ do giới hạn riêng tư.' if state.privacy_hold else
                            'Đã bật AI cho dữ liệu giả lập.' if action['enabled'] and self.chat_llm.settings.enabled else 'Đã tắt AI; sử dụng phản hồi cục bộ.')
            elif name == 'confirm_assessment':
                if not state.assessment_requested or state.pending_patient_fields:
                    raise ConversationError('assessment_confirmation_stale')
                confirmation_features = consume_confirmation(state, action['confirmation_token'], now=now)
                plan = ChatPlan('CONFIRMATION')
            else:
                raise ConversationError('invalid_action')
        else:
            reference, ambiguous = subject_reference(state, text)
            if ambiguous:
                state.patient.confirmation = None
                state.patient.results.clear()
                plan = ChatPlan('CLARIFICATION', clarify=True)
                fallback = 'Bạn đang cung cấp thông tin của ai? Hãy chọn một người hoặc dùng thao tác đổi chủ thể trước khi bổ sung dữ liệu.'
                allow_llm = False
            else:
                if reference != state.subject_reference:
                    switch_subject(state, reference, restore=True)
                from conversation.extraction import explicit_self
                if explicit_self(text) and reference == 'self':
                    state.subject_perspective = 'SELF'
                elif reference != 'self':
                    state.subject_perspective = 'THIRD_PARTY'
                data = extract_patient(text)
                if data.issues:
                    from core.features import FEATURE_NAMES
                    state.pending_patient_fields = [field for field in FEATURE_NAMES
                        if field in state.pending_patient_fields or any(field in issue for issue in data.issues)]
                    state.patient.confirmation = None
                    state.patient.results.clear()
                    state.patient.revision += 1
                    state.missing_information = list(state.pending_patient_fields)
                    fallback = 'Thông tin hoặc đơn vị chưa rõ/hợp lệ. Hãy cung cấp lại: ' + ', '.join(FEATURE_LABELS[field] for field in state.pending_patient_fields)
                    plan, allow_llm = ChatPlan('CLARIFICATION', clarify=True), False
                else:
                    if data.values:
                        update_features(state, data.values, turn_id=client_message_id, user_text=text,
                                        spans=data.spans, units=data.units)
                        state.pending_patient_fields = [field for field in state.pending_patient_fields
                                                        if field not in data.values]
                    if data.observations:
                        update_observations(state, data.observations, turn_id=client_message_id)
                        for key, field in (('test.hba1c', 'HbA1c_level'), ('test.glucose', 'blood_glucose_level')):
                            if data.observations.get(key, {}).get('value') == 'not_done':
                                state.patient.features.pop(field, None)
                                state.patient.provenance.pop(field, None)
                    elif data.note:
                        add_note(state, turn_id=client_message_id, text=data.note)
                        from services.knowledge_service import normalize
                        if 'chua tung xet nghiem hba1c' in normalize(data.note):
                            state.patient.features.pop('HbA1c_level', None)
                            state.patient.provenance.pop('HbA1c_level', None)
                    from services.knowledge_service import normalize
                    if 'quay lai' in normalize(text) and state.suspended_objective:
                        state.objective, state.suspended_objective = state.suspended_objective, None
                        state.missing_information = state.suspended_missing_information
                    plan = plan_turn(state, text, llm=self.chat_llm, budget=budget,
                                     supplied=bool(data.values or data.note or data.observations))
                    if plan.intent == 'KNOWLEDGE_QUERY':
                        if state.objective:
                            state.suspended_objective = state.objective
                            state.suspended_missing_information = list(state.missing_information)
                        state.objective = None
                        state.missing_information = []
                        update_topic(state, text)
                    elif plan.intent in ('PERSONAL_ASSESSMENT', 'PROVIDE_INFORMATION') and state.suspended_objective:
                        state.objective, state.suspended_objective = state.suspended_objective, None
                        state.missing_information = state.suspended_missing_information
                    if plan.warning:
                        warnings.append(plan.warning)
                        allow_llm = False
                    if plan.intent == 'EMERGENCY':
                        safety = 'EMERGENCY'
                        fallback, allow_llm = EMERGENCY, False
                    elif plan.clarify:
                        fallback, allow_llm = 'Bạn có thể nói rõ chủ đề hoặc thông tin muốn giải thích không?', False
                    elif plan.intent == 'GENERAL_CHAT':
                        fallback, allow_llm = 'Xin chào! Tôi là GlycoMAS, hỗ trợ kiến thức tiểu đường và phân tích dữ liệu mẫu có giới hạn.', False
                    elif plan.intent == 'OUT_OF_SCOPE':
                        fallback, allow_llm = 'Tôi chỉ hỗ trợ kiến thức tiểu đường và phân tích dữ liệu mẫu trong phạm vi học thuật.', False
                    elif plan.intent in ('PERSONAL_ASSESSMENT', 'PROVIDE_INFORMATION') or (plan.intent == 'FOLLOW_UP' and action_guidance(text)):
                        from services.knowledge_service import normalize
                        n = normalize(text)
                        if any(x in n for x in ('phan tich', 'danh gia nguy co', 'chay model', 'chay mo hinh', 'du doan nguy co')):
                            state.assessment_requested = True
                            state.objective = 'risk_assessment'
                        elif action_guidance(text) or data.observations:
                            state.objective = 'screening_guidance' if not state.assessment_requested else 'risk_assessment'
                        state.missing_information = (list(dict.fromkeys(missing_features(state) + state.pending_patient_fields)) if state.assessment_requested else
                            (['age'] if 'age' not in state.patient.features else []) +
                            ([] if symptoms_known(state) else ['symptoms']) +
                            ([] if any(key.startswith('test.') for key in state.patient.observations) else ['test_context']))
                        fallback = local_guidance(state, values=data.values, observations=data.observations,
                                                  synthesis=action_guidance(text))
                        if state.assessment_requested and not state.missing_information:
                            if not state.patient.confirmation or state.patient.confirmation['expires_at'] <= now:
                                issue_confirmation(state, now=now)
                            fallback = 'Đã đủ dữ liệu mẫu hợp lệ. Hãy kiểm tra patient_summary và xác nhận bộ dữ liệu hiện tại trước khi chạy model. Nhãn dataset/score không phải chẩn đoán hoặc xác suất mắc bệnh.'
                            allow_llm = False

        if not safety and not action and not plan.clarify and plan.intent in ('PERSONAL_ASSESSMENT', 'PROVIDE_INFORMATION', 'FOLLOW_UP'):
            from conversation.intent_router import guidance_knowledge
            plan.knowledge_needs, query = guidance_knowledge(state, text)
            if state.objective == 'screening_guidance':
                plan.query = query
        if safety:
            state.patient.confirmation = None
            state.patient.results.clear()
            state.assessment_requested = False
        if confirmation_features is not None:
            state.patient.results.clear()
            from conversation.intent_router import TOPICS
            query = TOPICS.get(state.current_topic)
            workflow = self.run(features=confirmation_features, request_id=request_id,
                                question=query, question_provided=query is not None)
            trace.extend(workflow.payload['steps'])
            available = workflow.payload['results']
            if available.get('dl_prediction') is not None and available.get('rule_based') is not None:
                for name in ('dl_prediction', 'rule_based'):
                    results[name] = {'subject_id': state.patient.subject_id,
                        'patient_revision': state.patient.revision, 'request_id': request_id,
                        'payload': deepcopy(workflow.payload['results'][name])}
                state.patient.results = deepcopy(results)
                if query is not None:
                    kg = available.get('kg_rag')
                    try:
                        if kg is None:
                            raise ValueError()
                        evidence = validated_evidence([ev for ev in workflow.evidence
                            if ev.get('agent') == 'kg_rag'], request_id)
                        knowledge = 'evidence' if evidence else 'no_evidence'
                        if not evidence and kg.get('response_kind') != 'no_evidence':
                            raise ValueError()
                    except Exception:
                        knowledge, evidence = 'error', []
                        warnings.append(workflow.payload.get('error_type') or 'unsafe_or_invalid_evidence')
                agent_text = self._chat_result_summary(results)
                fallback, allow_llm = agent_text, True
            else:
                warnings.append(workflow.payload.get('error_type') or 'analysis_unavailable')
                fallback, allow_llm = 'Chưa thể hoàn tất phân tích vì một Agent không sẵn sàng. Không có kết quả thay thế được tạo.', False
        elif not safety and plan.intent == 'CLARIFICATION' and state.patient.results and not plan.clarify:
            cached = state.patient.results
            if all(item['subject_id'] == state.patient.subject_id and
                   item['patient_revision'] == state.patient.revision for item in cached.values()):
                results = deepcopy(cached)
                agent_text = self._chat_result_summary(results)
                fallback = agent_text
        elif not safety and plan.query and not plan.clarify:
            kg_args = {'question': plan.query}
            if plan.knowledge_needs and getattr(self.agents['kg_rag'], 'accepts_knowledge_context', False) is True:
                from services.knowledge_applicability import chat_knowledge_context
                kg_args['context'] = chat_knowledge_context(state, plan.knowledge_needs)
            reply, step = self._invoke('kg_rag', request_id, **kg_args)
            trace.append(step)
            if reply.status == 'ok':
                try:
                    evidence = validated_evidence(reply.evidence, request_id)
                    if reply.payload.get('response_kind') == 'no_evidence' and not evidence:
                        knowledge = 'no_evidence'
                    elif reply.payload.get('response_kind') == 'grounded_extractive' and evidence:
                        knowledge = 'evidence'
                    else:
                        raise ValueError()
                except Exception:
                    evidence, knowledge = [], 'error'
                    warnings.append('unsafe_or_invalid_evidence')
            else:
                knowledge = 'error'
                warnings.append(reply.payload.get('error_type', 'knowledge_unavailable'))
            if plan.intent in ('KNOWLEDGE_QUERY', 'CLARIFICATION') or (plan.intent == 'FOLLOW_UP' and state.objective is None):
                fallback = ('Chưa có bằng chứng phù hợp trong Knowledge Graph; có thể trao đổi thông tin giáo dục chung và nêu rõ giới hạn.'
                            if knowledge != 'error' else 'Truy xuất tri thức đang gặp lỗi. Bạn có thể thử lại sau; chưa có giải thích được nguồn hỗ trợ.')
        from conversation.diagnostics import observe
        from conversation.grounding import relevant_evidence
        retrieved = evidence
        evidence = relevant_evidence(retrieved, state, plan.intent, plan.knowledge_needs)
        observe(stage='retrieval', intent=plan.intent, retrieved_ids=[ev['fact_id'] for ev in retrieved],
                selected_ids=[ev['fact_id'] for ev in evidence], query=plan.query, knowledge_needs=list(plan.knowledge_needs))
        for ev in retrieved:
            observe(stage='evidence', fact_id=ev['fact_id'], text=ev['excerpt'], source_url=ev['source']['url'],
                    selection='selected_topically_not_entailment' if ev in evidence else 'not_selected_for_intent')
        if retrieved and not evidence:
            warnings.append('evidence_not_relevant')
        state.intent = plan.intent
        if self.explanation_agent is None:
            from agents.explanation_agent import ExplanationAgent
            explanation = ExplanationAgent()
        else:
            explanation = self.explanation_agent
        start = perf_counter()
        reply = explanation.respond_chat(request_id, state=state, message=text, intent=plan.intent,
            budget=budget, evidence=evidence, knowledge_status=knowledge, fallback_text=fallback,
            agent_text=agent_text, allow_llm=allow_llm, warnings=warnings, agent_results=results,
            safety_template=bool(safety))
        trace.append(self._summary(reply, (perf_counter() - start) * 1000))
        from conversation.composition import knowledge_key
        shown = [knowledge_key(segment, reply.evidence) for segment in reply.payload.get('segments', [])
                 if segment['kind'] == 'kg']
        state.patient.displayed_knowledge = list(dict.fromkeys(state.patient.displayed_knowledge + shown))[-32:]
        for step in trace:
            if step['agent'] == 'kg_rag':
                step['action'] = 'retrieve_knowledge'
                step['result_summary'] = {'retrieved_count': len(retrieved), 'selected_count': len(evidence)}
            elif step['agent'] == 'explanation':
                step['action'] = 'compose_response'
                step['result_summary'] = {'used_count': len(reply.payload.get('sources', []))}
        payload = {**reply.payload, 'conversation_id': state.conversation_id,
            'retrieval_summary': {'retrieved_count': len(retrieved), 'selected_count': len(evidence),
                                  'used_count': len(reply.payload.get('sources', []))},
            'client_message_id': client_message_id, 'revision': state.revision + 1,
            'intent': plan.intent, 'agent_trace': trace, 'missing_information': state.missing_information,
            'subject_label': state.subject_display_labels.get(state.subject_reference) if not privacy_blocked and not state.privacy_hold else None,
            'missing_features': missing_features(state), 'subject_id': state.patient.subject_id,
            'patient_revision': state.patient.revision, 'patient_summary': deepcopy(state.patient.features),
            'confirmation_required': state.patient.confirmation is not None,
            'confirmation': deepcopy(state.patient.confirmation), 'agent_results': results}
        return AgentMessage(request_id, 'coordinator', 'ok', version='chat-v1', payload=payload, evidence=reply.evidence)

    @staticmethod
    def _summary(message: AgentMessage, duration_ms: float) -> dict[str, Any]:
        """Trace metadata, NOT raw patient features, question or source excerpts."""
        return {
            'agent': message.agent,
            'status': message.status,
            'version': message.version,
            'duration_ms': round(duration_ms, 3),
            'error_type': message.payload.get('error_type') if message.status == 'error' else None,
        }

    def _invoke(self, name: str, request_id: str, **kwargs: Any) -> tuple[AgentMessage, dict[str, Any]]:
        start = perf_counter()
        try:
            agent_result = self.agents[name].run(request_id=request_id, **kwargs)
            if (not isinstance(agent_result, AgentMessage)
                or agent_result.request_id != request_id
                or agent_result.agent != name
                or agent_result.status not in ('ok', 'error', 'skipped')
                or not isinstance(agent_result.payload, dict)
                or not isinstance(agent_result.evidence, list)
                or any(not isinstance(item, dict) for item in agent_result.evidence)
                or (name == 'patient_data' and agent_result.status == 'ok'
                    and (agent_result.payload.get('valid') is not True
                         or not isinstance(agent_result.payload.get('features'), dict)))):
                raise ValueError('Agent contract mismatch')
            msg = agent_result
        except Exception:  # fail closed; never leak user values or internal exception details
            msg = AgentMessage(
                request_id=request_id, agent=name, status='error', version='phase5',
                payload={'error_type': 'agent_execution_error'},
                error='Agent execution failed or returned an invalid contract.',
            )
        return msg, self._summary(msg, (perf_counter() - start) * 1000.0)

    @staticmethod
    def _skipped(request_id: str, name: str, reason: str) -> tuple[AgentMessage, dict[str, Any]]:
        msg = AgentMessage(
            request_id=request_id, agent=name, status='skipped',
            payload={'reason': reason}, version='phase5',
        )
        return msg, CoordinatorAgent._summary(msg, 0.0)

    def run(self, *, features: Any, question: Any = None,
            question_provided: bool = False, request_id: str | None = None) -> AgentMessage:
        """Run a single sequential request without persistent side effects.

        Question is optional. If absent, KG/RAG is explicitly marked skipped;
        the other 3 agents still run. If present, it must be a valid question.
        If KG fails after DL/rules succeeded, return error with partial results.
        """
        rid = request_id or str(uuid4())
        outcomes: dict[str, AgentMessage] = {}
        trace: list[dict[str, Any]] = []
        evidence: list[dict[str, Any]] = []

        def add(name: str, message: AgentMessage, stage_trace: dict[str, Any]):
            outcomes[name] = message
            trace.append(stage_trace)
            if message.status == 'ok':
                for item in message.evidence:
                    # No mutation of each agent's own evidence.
                    evidence.append({**item, 'agent': name})

        def skip_rest(reason: str):
            for name in self.ORDER:
                if name not in outcomes:
                    add(name, *self._skipped(rid, name, reason))

        def finish(status: str, workflow_status: str, error_type: str | None = None):
            # Keep the four outputs independent: never merge rule flags with model labels.
            results = {name: (outcomes[name].payload if outcomes[name].status == 'ok' else None)
                       for name in self.ORDER}
            steps = [{**t} for t in trace]
            problems = [{ 'agent': name,
                          'error_type': outcomes[name].payload.get('error_type', 'unknown'),
                          'message': outcomes[name].error,
                          'issues': outcomes[name].payload.get('issues', [])}
                        for name in self.ORDER if outcomes[name].status == 'error']
            return AgentMessage(
                request_id=rid, agent='coordinator', status=status, version=self.VERSION,
                payload={
                    'workflow_status': workflow_status,
                    'results': results,
                    'steps': steps,
                    'problems': problems,
                    'error_type': error_type,
                    'question_provided': bool(question_provided),
                    'knowledge_status': outcomes['kg_rag'].status,
                    'explanation_status': 'not_implemented',
                    'monitoring_status': 'not_implemented',
                    'report_ready': False,
                    'limitations': [
                        'This is a course prototype, not a medical diagnosis.',
                        'The DL score is not a calibrated disease probability.',
                        'Rule flags are educational references, not treatment advice.',
                        'An evidence-grounded report and persistent audit require later phases.',
                    ],
                },
                evidence=evidence,
                error='One or more required agents failed.' if status == 'error' else None,
            )

        # Input validation must precede all intelligent operations.
        add('patient_data', *self._invoke('patient_data', rid, features=features))
        if outcomes['patient_data'].status != 'ok':
            skip_rest('patient_data_failed')
            problem = outcomes['patient_data'].payload.get('error_type', 'agent_execution_error')
            return finish('error', 'failed', problem)

        # Prevent expensive inference for malformed optional knowledge questions.
        if question_provided:
            try:
                question = validate_question(question)
            except KnowledgeQueryError:
                # No KG query executed; record the validation error without echoing text.
                invalid = AgentMessage(rid, 'kg_rag', 'error',
                                       payload={'error_type': 'invalid_question'},
                                       version='phase5', error='Question is invalid (3..500 searchable characters required).')
                add('dl_prediction', *self._skipped(rid, 'dl_prediction', 'invalid_question'))
                add('rule_based', *self._skipped(rid, 'rule_based', 'invalid_question'))
                add('kg_rag', invalid, self._summary(invalid, 0.0))
                return finish('error', 'failed', 'invalid_question')

        add('dl_prediction', *self._invoke('dl_prediction', rid,
                                          features=outcomes['patient_data'].payload['features']))
        if outcomes['dl_prediction'].status != 'ok':
            skip_rest('dl_prediction_failed')
            return finish('error', 'failed', outcomes['dl_prediction'].payload.get('error_type', 'agent_execution_error'))

        add('rule_based', *self._invoke('rule_based', rid,
                                      features=outcomes['patient_data'].payload['features'],
                                      prediction=outcomes['dl_prediction'].payload))
        if outcomes['rule_based'].status != 'ok':
            skip_rest('rule_based_failed')
            return finish('error', 'failed', outcomes['rule_based'].payload.get('error_type', 'agent_execution_error'))

        if question_provided:
            add('kg_rag', *self._invoke('kg_rag', rid, question=question))
            if outcomes['kg_rag'].status != 'ok':
                return finish('error', 'partial', outcomes['kg_rag'].payload.get('error_type', 'agent_execution_error'))
        else:
            add('kg_rag', *self._skipped(rid, 'kg_rag', 'question_not_provided'))
        return finish('ok', 'completed')

    def run_with_explanation(self, *, features: Any, question: Any = None,
                             question_provided: bool = False,
                             request_id: str | None = None) -> AgentMessage:
        """Phase 6: Coordinator invokes the existing four agents, THEN Explanation.

        /api/workflow/run deliberately retains its Phase 5 contract; this method
        powers /api/report/generate. Never generate a report from partial or
        failed workflows. Reporting does not write patient data or audit records.
        """
        base = self.run(features=features, question=question,
                        question_provided=question_provided, request_id=request_id)
        rid = base.request_id
        result_payload = dict(base.payload)
        steps = [dict(stage) for stage in result_payload['steps']]
        results = dict(result_payload['results'])
        problems = [dict(problem) for problem in result_payload['problems']]
        explanation = None
        if base.status != 'ok':
            explanation, trace = self._skipped(rid, 'explanation', 'incomplete_upstream_workflow')
        elif self.explanation_agent is None:
            explanation = AgentMessage(
                request_id=rid, agent='explanation', status='error',
                payload={'error_type': 'explanation_unavailable'},
                version='phase6', error='Explanation Agent is not configured.',
            )
            trace = self._summary(explanation, 0.0)
        else:
            start = perf_counter()
            try:
                reply = self.explanation_agent.run(request_id=rid, workflow=base)
                if (not isinstance(reply, AgentMessage) or reply.request_id != rid
                    or reply.agent != 'explanation' or reply.status not in ('ok', 'error')
                    or not isinstance(reply.payload, dict)
                    or not isinstance(reply.evidence, list)
                    or (reply.status == 'ok' and
                        (not isinstance(reply.payload.get('report'), dict)
                         or reply.payload['report'].get('report_kind') != 'educational_evidence_grounded_not_diagnosis'))):
                    raise ValueError('Explanation Agent message contract mismatch')
                explanation = reply
            except Exception:
                explanation = AgentMessage(
                    request_id=rid, agent='explanation', status='error',
                    payload={'error_type': 'explanation_execution_error'}, version='phase6',
                    error='Explanation Agent failed or returned an invalid contract.',
                )
            trace = self._summary(explanation, (perf_counter() - start) * 1000.0)

        steps.append(trace)
        results['explanation'] = explanation.payload if explanation.status == 'ok' else None
        success = base.status == 'ok' and explanation.status == 'ok'
        if explanation.status == 'error':
            problems.append({'agent': 'explanation',
                             'error_type': explanation.payload.get('error_type', 'unknown'),
                             'message': explanation.error, 'issues': []})
        result_payload.update({
            'results': results, 'steps': steps, 'problems': problems,
            'explanation_status': explanation.status,
            'report_ready': success,
            'report': explanation.payload['report'] if success else None,
        })
        if success:
            result_payload['workflow_status'] = 'completed'
            result_payload['error_type'] = None
        elif base.status == 'ok':
            result_payload['workflow_status'] = 'partial'
            result_payload['error_type'] = explanation.payload.get('error_type', 'explanation_execution_error')
        # If upstream already failed, preserve its status/error/partial results.
        return AgentMessage(
            request_id=rid, agent='coordinator',
            status='ok' if success else 'error', version=self.VERSION,
            payload=result_payload,
            evidence=list(base.evidence),  # Original agent provenance, no duplication
            error=None if success else (
                base.error if base.status == 'error' else 'Explanation report generation failed.'
            ),
        )

    def run_full_with_monitoring(self, *, features: Any, question: Any = None,
                                 question_provided: bool = False,
                                 monitoring_agent: Any,
                                 request_id: str | None = None) -> AgentMessage:
        """Phase 8 full MAS: Coordinate patient -> DL -> rules -> KG -> Explanation -> Monitoring.

        Monitoring is intentionally invoked even if an earlier agent fails,
        so failures appear in metadata-only SQLite audit records.
        """
        base = self.run_with_explanation(
            features=features, question=question,
            question_provided=question_provided, request_id=request_id)
        monitor_started = perf_counter()
        try:
            monitor = monitoring_agent.run(request_id=base.request_id,
                                           workflow=base, route_kind='assess')
            if (not isinstance(monitor, AgentMessage)
                or monitor.request_id != base.request_id or monitor.agent != 'monitoring'
                or monitor.status not in ('ok', 'error')
                or not isinstance(monitor.payload, dict)):
                raise ValueError('Monitoring Agent contract mismatch')
        except Exception:
            monitor = AgentMessage(base.request_id, 'monitoring', 'error',
                                   payload={'error_type': 'audit_storage_unavailable'},
                                   version='monitoring-phase8', error='Monitoring execution failed.')
        payload = {**base.payload,
                   'steps': [*base.payload.get('steps', []),
                             self._summary(monitor, (perf_counter() - monitor_started) * 1000.0)],
                   'monitoring_status': monitor.status,
                   'audit_recorded': monitor.status == 'ok'}
        success = base.status == 'ok' and monitor.status == 'ok'
        if monitor.status == 'error':
            payload['error_type'] = 'audit_storage_unavailable'
            if base.status == 'ok':
                payload['workflow_status'] = 'partial'
        return AgentMessage(
            request_id=base.request_id, agent='coordinator', version=self.VERSION,
            status='ok' if success else 'error', payload=payload,
            evidence=list(base.evidence),
            error=None if success else (
                'Monitoring audit storage is unavailable.' if monitor.status == 'error' else base.error),
        )
