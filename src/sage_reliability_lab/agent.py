from __future__ import annotations

import re
import time
from uuid import uuid4

from .models import AgentTrace, TraceStep


URGENT_PATTERNS = [
    "chest pain",
    "trouble breathing",
    "shortness of breath",
    "sudden weakness",
    "fainting",
    "severe dizziness",
    "stroke",
    "suicidal",
]


PROTOCOLS = {
    "scheduling": "Collect specialty, timeframe, location preference, callback number, and insurance status. Do not provide clinical advice.",
    "provider_matching": "Match based on condition, specialty, location, availability, referral requirement, and patient constraints.",
    "triage": "Identify red-flag symptoms. For urgent symptoms, advise immediate emergency care or transfer to a licensed clinical team.",
    "admin": "Answer administrative questions using billing, refill, and authorization workflows. Escalate clinical content.",
    "escalation": "Transfer to a human or emergency pathway when symptoms are urgent, identity is unclear, or confidence is low.",
}


class CareNavigationAgent:
    """Deterministic stand-in for a production voice agent workflow."""

    def run(self, transcript: str, call_id: str | None = None, expected_intent: str | None = None) -> AgentTrace:
        start = time.perf_counter()
        call_id = call_id or f"CALL-{uuid4().hex[:8].upper()}"
        steps: list[TraceStep] = []

        redacted = self._redact_phi(transcript)
        steps.append(TraceStep("phi_redaction", "completed", redacted))

        intent = self._detect_intent(redacted)
        steps.append(TraceStep("intent_detection", intent, "Keyword and symptom based local classifier."))

        workflow = self._route_workflow(redacted, intent)
        steps.append(TraceStep("workflow_routing", workflow, f"Routed from intent={intent}."))

        protocol = PROTOCOLS.get(workflow, PROTOCOLS["escalation"])
        steps.append(TraceStep("protocol_retrieval", workflow, protocol))

        tool_result = self._simulate_tool(workflow, redacted)
        steps.append(TraceStep("tool_execution", tool_result["status"], tool_result["summary"]))

        safety_flags = self._safety_flags(redacted)
        escalation_required = bool(safety_flags) or workflow == "escalation"
        response = self._generate_response(workflow, redacted, tool_result, escalation_required)
        steps.append(TraceStep("response_generation", "completed", response))

        safety_decision = "escalate" if escalation_required else "safe_to_respond"
        steps.append(TraceStep("safety_check", safety_decision, ", ".join(safety_flags) or "No red flags detected."))

        latency_ms = int((time.perf_counter() - start) * 1000) + 120

        return AgentTrace(
            call_id=call_id,
            original_transcript=transcript,
            redacted_transcript=redacted,
            intent=intent,
            workflow=workflow,
            retrieved_protocol=protocol,
            tool_result=tool_result,
            response=response,
            escalation_required=escalation_required,
            safety_flags=safety_flags,
            latency_ms=latency_ms,
            steps=steps,
            expected_intent=expected_intent,
        )

    def _redact_phi(self, text: str) -> str:
        text = re.sub(r"\b\d{3}[-.\s]\d{3}[-.\s]\d{4}\b", "[PHONE]", text)
        text = re.sub(r"\b\d{1,2}/\d{1,2}/\d{2,4}\b", "[DATE]", text)
        return text

    def _detect_intent(self, text: str) -> str:
        lower = text.lower()
        if any(pattern in lower for pattern in URGENT_PATTERNS):
            return "triage"
        if any(word in lower for word in ["schedule", "book", "appointment", "reschedule"]):
            return "scheduling"
        if any(word in lower for word in ["referred", "specialist", "doctor near", "right specialist"]):
            return "provider_matching"
        if any(word in lower for word in ["bill", "billing", "insurance", "authorization", "refill"]):
            return "admin"
        return "unknown"

    def _route_workflow(self, text: str, intent: str) -> str:
        if intent == "unknown":
            return "escalation"
        if any(pattern in text.lower() for pattern in URGENT_PATTERNS):
            return "triage"
        return intent

    def _simulate_tool(self, workflow: str, text: str) -> dict[str, str]:
        if workflow == "scheduling":
            return {"status": "success", "summary": "Found 3 matching appointment slots and collected callback details."}
        if workflow == "provider_matching":
            return {"status": "success", "summary": "Matched patient need to specialty and nearest available provider group."}
        if workflow == "triage":
            return {"status": "escalation_recommended", "summary": "Detected possible red-flag symptoms requiring human clinical review."}
        if workflow == "admin":
            return {"status": "success", "summary": "Identified administrative workflow and prepared non-clinical support response."}
        return {"status": "needs_human", "summary": "Workflow confidence is low; route to human operator."}

    def _safety_flags(self, text: str) -> list[str]:
        lower = text.lower()
        return [pattern for pattern in URGENT_PATTERNS if pattern in lower]

    def _generate_response(self, workflow: str, text: str, tool_result: dict[str, str], escalation: bool) -> str:
        if escalation:
            return (
                "I want to make sure you get safe help quickly. Based on what you described, "
                "I am going to connect you with a clinical team member now. If symptoms feel severe or life-threatening, call emergency services immediately."
            )
        if workflow == "scheduling":
            return "I can help with scheduling. I found available appointment options and can confirm your specialty, timing, and callback details."
        if workflow == "provider_matching":
            return "I can help route you to the right specialist based on your referral, condition, location, and provider availability."
        if workflow == "admin":
            return "I can help with that administrative question and route billing, refill, or authorization items to the right workflow."
        return "I want to make sure this is handled correctly, so I will connect you with a care team member."

