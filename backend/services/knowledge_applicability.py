"""Conservative retrieval annotations, never a medical eligibility decision."""
from __future__ import annotations
import math


def valid_conditions(conditions):
    if not isinstance(conditions, dict):
        return False
    for key, value in conditions.items():
        if key in ('age_min', 'age_max', 'bmi_min', 'bmi_max'):
            if type(value) not in (int, float) or not math.isfinite(value) or not 0 <= value <= 150:
                return False
        elif key in ('symptomatic', 'pregnant', 'known_diabetes', 'normal_prior_test',
                     'uspstf_bmi_scope', 'classic_symptoms_or_crisis'):
            if type(value) is not bool or (key in ('uspstf_bmi_scope', 'classic_symptoms_or_crisis') and not value):
                return False
        else:
            return False
    return all(conditions.get(f + '_min', 0) <= conditions.get(f + '_max', 150) for f in ('age', 'bmi'))


def _special(key, context):
    if key == 'classic_symptoms_or_crisis':
        values = [context.get(k) for k in ('classic_hyperglycemia_symptoms', 'hyperglycemic_crisis')]
        return True if any(v is True for v in values) else False if all(v is False for v in values) else None
    bmi = context.get('bmi')
    if type(bmi) not in (int, float) or not math.isfinite(bmi):
        return None
    if bmi >= 25:
        return True
    if bmi < 23:
        return False
    asian = context.get('asian_american')
    return asian if type(asian) is bool else None


def applicability(conditions: dict, context: dict | None = None) -> str:
    context = context or {}
    if not valid_conditions(conditions):
        raise ValueError('Malformed knowledge conditions')
    unknown = False
    for key, expected in conditions.items():
        field = key.removesuffix('_min').removesuffix('_max')
        value = _special(key, context) if key in ('uspstf_bmi_scope', 'classic_symptoms_or_crisis') else context.get(field)
        if value is None:
            unknown = True
            continue
        if key.endswith('_min'):
            if type(value) not in (float, int) or not math.isfinite(value):
                unknown = True
            elif value < expected:
                return 'EXCLUDED'
        elif key.endswith('_max'):
            if type(value) not in (float, int) or not math.isfinite(value):
                unknown = True
            elif value > expected:
                return 'EXCLUDED'
        elif type(value) is not bool:
            unknown = True
        elif value != expected:
            return 'EXCLUDED'
    return 'UNKNOWN' if unknown else 'MATCH'


def chat_knowledge_context(state, needs) -> dict:
    """Typed minimum only. No names, notes, IDs, raw messages or inferred ethnicity."""
    values = {key: state.patient.features[key] for key in ('age', 'bmi')
              if key in state.patient.features}
    if any(key.startswith('symptom.') and item.get('value') is True
           for key, item in state.patient.observations.items()):
        values['symptomatic'] = True
    # A negated symptom is NOT evidence that every relevant symptom is absent.
    return {'needs': list(needs), 'patient': values}
