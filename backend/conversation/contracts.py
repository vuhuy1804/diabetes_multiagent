"""State nội bộ, không phải input đáng tin cậy do HTTP client cung cấp."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any
from uuid import uuid4


class ConversationError(ValueError):
    def __init__(self, code: str):
        self.code = code
        super().__init__(code)  # Không chứa values, token hoặc raw exception.


@dataclass(repr=False)
class Message:
    message_id: str
    role: str
    text: str
    subject_id: str


@dataclass(repr=False)
class PatientContext:
    subject_id: str = field(default_factory=lambda: str(uuid4()))
    revision: int = 0
    features: dict[str, Any] = field(default_factory=dict)
    provenance: dict[str, dict[str, Any]] = field(default_factory=dict)
    notes: list[dict[str, str]] = field(default_factory=list)
    # User-reported context, separate from model features; never inferred diagnoses.
    observations: dict[str, dict[str, Any]] = field(default_factory=dict)
    # Bounded fingerprints of displayed public KG claims/citations, per subject.
    displayed_knowledge: list[str] = field(default_factory=list)
    results: dict[str, Any] = field(default_factory=dict)
    confirmation: dict[str, Any] | None = None


@dataclass(repr=False)
class ConversationState:
    conversation_id: str
    created_at: float
    updated_at: float
    revision: int = 0
    history: list[Message] = field(default_factory=list)
    patient: PatientContext = field(default_factory=PatientContext)
    current_topic: str | None = None
    intent: str | None = None
    missing_information: list[str] = field(default_factory=list)
    history_truncated: bool = False
    # Consent gắn với provider/model, không phải cờ cho phép mọi external service.
    consent: dict[str, str] | None = None
    receipts: dict[str, dict[str, Any]] = field(default_factory=dict)
    subject_reference: str = 'self'
    subject_perspective: str = 'GENERAL'
    assessment_requested: bool = False
    pending_patient_fields: list[str] = field(default_factory=list)
    objective: str | None = None
    suspended_objective: str | None = None
    suspended_missing_information: list[str] = field(default_factory=list)
    subject_aliases: dict[str, str] = field(default_factory=dict)
    # Generic honorific -> alias association only; no display names.
    subject_roles: dict[str, str] = field(default_factory=dict)
    # Local-only labels; explicitly excluded from provider context by whitelist.
    subject_display_labels: dict[str, str] = field(default_factory=dict)
    subject_memory: dict[str, Any] = field(default_factory=dict)
    synthetic_demo: bool = False
    demo_authorization: dict[str, str] | None = None
    demo_mode: bool = False
    structured_summary: dict[str, Any] = field(default_factory=dict)
    privacy_hold: bool = False
    ai_mode_disabled: bool = False


@dataclass(frozen=True, repr=False)
class ConversationHandle:
    conversation_id: str
    token: str


@dataclass(frozen=True, repr=False)
class TurnResult:
    response: dict[str, Any]
    revision: int
    replayed: bool = False
