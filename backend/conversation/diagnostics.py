"""Opt-in in-process evaluation sink; never logs, persists or exposes HTTP diagnostics."""
from contextlib import contextmanager
from contextvars import ContextVar

_sink = ContextVar('chat_evaluation_sink', default=None)
_FIELDS = frozenset({'stage', 'outcome', 'reason', 'index', 'kind', 'support_ids', 'patient_refs',
    'text', 'candidate_text', 'diagnostics', 'method', 'retrieved_ids', 'selected_ids', 'used_ids',
    'fact_id', 'selection', 'history_truncated', 'input_reserved', 'intent', 'content_types', 'source_url',
    'budget', 'query', 'knowledge_needs'})


@contextmanager
def evaluation_capture(records, *, synthetic=False, include_text=False):
    if include_text and not synthetic:
        raise ValueError('Synthetic evaluation required for text capture')
    token = _sink.set((records, include_text))
    try:
        yield
    finally:
        _sink.reset(token)


def observe(**data):
    sink = _sink.get()
    if sink is None:
        return
    records, include_text = sink
    row = {key: value for key, value in data.items() if key in _FIELDS}
    if 'diagnostics' in row:
        from services.llm_service import _safe_diagnostics
        row['diagnostics'] = _safe_diagnostics(row['diagnostics'])
    for key in ('text', 'candidate_text'):
        if key in row:
            if include_text:
                row[key] = str(row[key])[:4000]
            else:
                row.pop(key)
    # Diagnostics callers only pass LLMError.diagnostics (already whitelisted).
    records.append(row)
