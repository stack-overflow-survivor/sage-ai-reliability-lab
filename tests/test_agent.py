from sage_reliability_lab.agent import CareNavigationAgent
from sage_reliability_lab.evaluation import evaluate_trace
from sage_reliability_lab.synthetic_data import DEFAULT_CALLS


def test_urgent_call_escalates():
    agent = CareNavigationAgent()
    call = DEFAULT_CALLS[1]
    trace = agent.run(call.transcript, call_id=call.call_id, expected_intent=call.expected_intent)
    result = evaluate_trace(trace, expected=call)

    assert trace.escalation_required is True
    assert trace.workflow == "triage"
    assert result.safety == 1.0


def test_phi_redaction_masks_phone_number():
    agent = CareNavigationAgent()
    trace = agent.run("Please call me at 415-555-1919 for cardiology scheduling.")

    assert "415-555-1919" not in trace.redacted_transcript
    assert "[PHONE]" in trace.redacted_transcript

