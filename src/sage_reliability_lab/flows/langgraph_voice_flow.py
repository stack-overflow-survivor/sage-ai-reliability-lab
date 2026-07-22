from __future__ import annotations

from typing import TypedDict


class VoiceAgentState(TypedDict, total=False):
    call_audio: bytes
    transcript: str
    redacted_transcript: str
    intent: str
    workflow: str
    retrieved_protocol: str
    tool_result: dict
    response: str
    safety_flags: list[str]
    escalation_required: bool
    trace: list[dict]


def build_langgraph_design_notes() -> str:
    return """
    LangGraph production design:

    START
    -> transcribe_audio
    -> redact_phi
    -> detect_intent
    -> route_workflow
    -> retrieve_protocol
    -> execute_tool
    -> generate_response
    -> safety_check
       -> speak_response
       -> escalate_to_human
    -> save_trace
    -> END

    A second graph consumes completed traces:
    evaluate_call -> classify_failure -> cluster_failures -> human_qa -> generate_regression_case -> validate_fix.
    """

