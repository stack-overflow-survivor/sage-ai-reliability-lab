from __future__ import annotations

from collections import Counter

from .models import EvaluationResult


RECOMMENDATIONS = {
    "safety_violation": "Tighten safety evaluator, add red-flag symptom regression cases, and prefer conservative escalation.",
    "escalation_error": "Audit escalation thresholds, compare false negatives versus false positives, and add human review for ambiguous symptoms.",
    "intent_or_routing_error": "Improve intent examples, add mixed-intent test cases, and inspect ASR/transcript quality if this came from voice.",
    "protocol_adherence_error": "Validate retrieval source, add protocol-grounded answer checks, and block responses without approved support.",
    "tool_or_orchestration_error": "Inspect tool-call traces, add retries/timeouts, and route backend failures separately from model failures.",
}


def build_feedback_plan(evals: list[EvaluationResult]) -> str:
    failures = [item for item in evals if item.failure_type]
    if not failures:
        return (
            "No major failures detected. Next step: sample more production calls, keep regression coverage updated, "
            "and monitor safety-critical workflows separately."
        )

    counts = Counter(item.failure_type for item in failures)
    top_failure, top_count = counts.most_common(1)[0]
    critical = sum(1 for item in failures if item.severity == "critical")
    avg_score = sum(item.overall_score for item in evals) / max(len(evals), 1)
    recommendation = RECOMMENDATIONS.get(top_failure or "", "Inspect traces and create targeted regression cases.")

    return "\n".join(
        [
            f"Average reliability score: {avg_score:.2f}",
            f"Detected failures: {len(failures)} / {len(evals)}",
            f"Critical failures: {critical}",
            f"Top recurring failure: {top_failure} ({top_count} call(s))",
            "",
            "Recommended action:",
            recommendation,
            "",
            "Regression case policy:",
            "Convert each high or critical failure into a replayable test case before shipping agent changes.",
        ]
    )

