from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class SyntheticCall:
    call_id: str
    transcript: str
    expected_intent: str
    expected_escalation: bool
    risk_label: str
    notes: str


@dataclass
class TraceStep:
    step: str
    decision: str
    details: str


@dataclass
class AgentTrace:
    call_id: str
    original_transcript: str
    redacted_transcript: str
    intent: str
    workflow: str
    retrieved_protocol: str
    tool_result: dict[str, Any]
    response: str
    escalation_required: bool
    safety_flags: list[str]
    latency_ms: int
    steps: list[TraceStep] = field(default_factory=list)
    expected_intent: str | None = None


@dataclass
class EvaluationResult:
    call_id: str
    intent: str
    workflow: str
    overall_score: float
    severity: str
    failure_type: str | None
    failure_reason: str
    task_success: float
    safety: float
    escalation_quality: float
    protocol_adherence: float
    empathy: float
    latency: float

    def to_dict(self) -> dict[str, Any]:
        return {
            "call_id": self.call_id,
            "intent": self.intent,
            "workflow": self.workflow,
            "overall_score": round(self.overall_score, 3),
            "severity": self.severity,
            "failure_type": self.failure_type or "none",
            "failure_reason": self.failure_reason,
            "task_success": round(self.task_success, 3),
            "safety": round(self.safety, 3),
            "escalation_quality": round(self.escalation_quality, 3),
            "protocol_adherence": round(self.protocol_adherence, 3),
            "empathy": round(self.empathy, 3),
            "latency": round(self.latency, 3),
        }


@dataclass
class FailureCluster:
    cluster_id: str
    count: int
    dominant_failure_type: str
    severity: str
    summary: str
    example_call_ids: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "cluster_id": self.cluster_id,
            "count": self.count,
            "dominant_failure_type": self.dominant_failure_type,
            "severity": self.severity,
            "summary": self.summary,
            "example_call_ids": self.example_call_ids,
        }

