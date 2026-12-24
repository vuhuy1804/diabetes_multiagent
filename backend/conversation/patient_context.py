"""Patient features/observations có provenance; invalidation và confirmation theo subject."""
from __future__ import annotations

from copy import deepcopy
from datetime import datetime, timedelta, timezone
import hmac
import secrets
from typing import Any

from conversation.contracts import ConversationError, ConversationState, PatientContext
from core.features import FEATURE_NAMES
from core.patient_data import normalize_partial_patient_features, normalize_patient_features


def update_features(state: ConversationState, updates: dict[str, Any], *,
                    turn_id: str, user_text: str, spans: dict[str, tuple[int, int]],
                    units: dict[str, str] | None = None):
    """Caller đã resolve subject/phủ định; span và unit là điều kiện cần, chưa đủ.

    Giai đoạn 3 phải yêu cầu xác nhận nếu extraction mơ hồ; helper này chỉ nhận
    updates đã được tầng điều phối kiểm tra, không nhận trực tiếp model output.
    """
    if (not isinstance(user_text, str) or not isinstance(turn_id, str) or not turn_id
            or not isinstance(spans, dict) or not isinstance(updates, dict)
            or set(spans) != set(updates)):
        raise ConversationError('invalid_patient_provenance')
    clean, _ = normalize_partial_patient_features(updates)
    units = units or {}
    required_units = {'HbA1c_level': '%', 'blood_glucose_level': 'mg/dL'}
    provenance = {}
    for name in clean:
        span = spans[name]
        if (not isinstance(span, (tuple, list)) or len(span) != 2
                or any(type(n) is not int for n in span)
                or not 0 <= span[0] < span[1] <= len(user_text)):
            raise ConversationError('invalid_patient_provenance')
        if name in required_units and units.get(name) != required_units[name]:
            raise ConversationError('ambiguous_measurement_unit')
        provenance[name] = {
            'turn_id': turn_id, 'subject_id': state.patient.subject_id,
            'source': 'user_reported', 'excerpt': user_text[span[0]:span[1]],
            'unit': units.get(name),
        }
    if clean:
        state.patient.revision += 1
        state.patient.features.update(clean)
        state.patient.provenance.update(provenance)
        state.patient.results.clear()
        state.patient.confirmation = None


def add_note(state: ConversationState, *, turn_id: str, text: str):
    if (not isinstance(text, str) or not 1 <= len(text.strip()) <= 1000
            or not isinstance(turn_id, str) or not turn_id):
        raise ConversationError('invalid_patient_note')
    state.patient.notes.append({'turn_id': turn_id, 'text': text,
                                'subject_id': state.patient.subject_id, 'source': 'user_reported'})
    state.patient.revision += 1
    state.patient.results.clear()
    state.patient.confirmation = None


def switch_subject(state: ConversationState, reference: str = 'self', *, restore=False):
    from dataclasses import asdict
    state.subject_memory[state.subject_reference] = {
        'patient': asdict(state.patient), 'objective': state.objective,
        'missing_information': list(state.missing_information),
        'assessment_requested': state.assessment_requested,
        'pending_patient_fields': list(state.pending_patient_fields),
        'suspended_objective': state.suspended_objective,
        'suspended_missing_information': list(state.suspended_missing_information),
        'current_topic': state.current_topic}
    state.subject_memory[state.subject_reference]['subject_perspective'] = state.subject_perspective
    prior = state.subject_memory.get(reference) if restore else None
    state.patient = PatientContext()
    state.history.clear()
    state.current_topic = state.intent = None
    state.missing_information.clear()
    state.subject_reference = reference
    state.subject_perspective = 'THIRD_PARTY' if reference != 'self' else 'GENERAL'
    state.assessment_requested = False
    state.objective = None
    state.pending_patient_fields.clear()
    state.suspended_objective = None
    state.suspended_missing_information = []
    if prior:
        state.subject_perspective = prior.get('subject_perspective', 'GENERAL')
        state.patient = PatientContext(**deepcopy(prior['patient']))
        state.patient.confirmation = None
        for field in ('objective', 'missing_information', 'assessment_requested', 'pending_patient_fields',
                      'suspended_objective', 'suspended_missing_information', 'current_topic'):
            setattr(state, field, deepcopy(prior[field]))


def update_observations(state: ConversationState, observations: dict, *, turn_id: str):
    """Typed user reports survive history eviction; same keys replace corrections."""
    if not observations:
        return
    allowed = {'symptom.thirst': 'symptoms', 'symptom.frequent_urination': 'symptoms',
        'symptom.fatigue': 'symptoms', 'symptom.weight_loss': 'symptoms', 'symptom.status': 'symptoms',
        'test.hba1c': 'test_history', 'test.glucose': 'test_history', 'family.diabetes': 'family_history'}
    if not isinstance(turn_id, str) or not turn_id:
        raise ConversationError('invalid_patient_provenance')
    for key, item in observations.items():
        if (key not in allowed or not isinstance(item, dict) or item.get('category') != allowed[key]
                or not isinstance(item.get('excerpt'), str) or not 1 <= len(item['excerpt']) <= 1000
                or (key.startswith('test.') and item.get('value') not in ('done', 'not_done'))
                or (key == 'symptom.status' and item.get('value') not in ('UNKNOWN', 'REPORTED_ABSENT', 'PRESENT'))
                or (not key.startswith('test.') and key != 'symptom.status' and type(item.get('value')) is not bool)):
            raise ConversationError('invalid_patient_provenance')
    status = observations.get('symptom.status', {}).get('value')
    if status in ('REPORTED_ABSENT', 'UNKNOWN'):
        # A correction supersedes earlier symptom claims, without inventing
        # individual negative findings. Provenance of the correction is retained.
        state.patient.observations = {key: item for key, item in state.patient.observations.items()
                                      if not key.startswith('symptom.')}
    for key, item in observations.items():
        state.patient.observations[key] = {**deepcopy(item), 'turn_id': turn_id,
            'subject_id': state.patient.subject_id, 'source': 'user_reported'}
    if (status is None and any(key.startswith('symptom.') for key in observations)
            and state.patient.observations.get('symptom.status', {}).get('value') == 'PRESENT'
            and not any(key != 'symptom.status' and key.startswith('symptom.') and item['value'] is True
                        for key, item in state.patient.observations.items())):
        state.patient.observations.pop('symptom.status', None)
    state.patient.revision += 1
    state.patient.results.clear()
    state.patient.confirmation = None


def missing_features(state: ConversationState) -> list[str]:
    return [name for name in FEATURE_NAMES if name not in state.patient.features]


def issue_confirmation(state: ConversationState, *, now: float, ttl: float = 300) -> str:
    normalize_patient_features(state.patient.features)  # Không bypass full schema.
    if not 0 < ttl <= 300:
        raise ConversationError('invalid_confirmation_ttl')
    token = secrets.token_urlsafe(32)
    state.patient.confirmation = {
        'token': token, 'subject_id': state.patient.subject_id,
        'patient_revision': state.patient.revision, 'expires_at': now + ttl,
        'expires_at_utc': (datetime.now(timezone.utc) + timedelta(seconds=ttl)).isoformat(),
    }
    return token


def consume_confirmation(state: ConversationState, token: str, *, now: float) -> dict[str, Any]:
    pending = state.patient.confirmation
    if (not pending or not isinstance(token, str)
            or not hmac.compare_digest(token.encode(), pending['token'].encode())
            or pending['expires_at'] <= now
            or pending['subject_id'] != state.patient.subject_id
            or pending['patient_revision'] != state.patient.revision):
        raise ConversationError('assessment_confirmation_stale')
    clean, _ = normalize_patient_features(state.patient.features)
    state.patient.confirmation = None
    return deepcopy(clean)


def set_consent(state: ConversationState, *, provider: str, model: str,
                granted: bool, synthetic_data_only: bool):
    if (type(granted) is not bool or type(synthetic_data_only) is not bool
            or not isinstance(provider, str) or not provider
            or not isinstance(model, str) or not model):
        raise ConversationError('invalid_consent')
    state.consent = ({'provider': provider, 'model': model, 'data_policy': 'synthetic_only'}
                     if granted and synthetic_data_only else None)
