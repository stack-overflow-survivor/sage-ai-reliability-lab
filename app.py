from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

import gradio as gr
import pandas as pd

from sage_reliability_lab.agent import CareNavigationAgent
from sage_reliability_lab.clustering import cluster_failures
from sage_reliability_lab.evaluation import evaluate_trace
from sage_reliability_lab.feedback import build_feedback_plan
from sage_reliability_lab.synthetic_data import DEFAULT_CALLS, generate_synthetic_calls


agent = CareNavigationAgent()


def run_single_call(transcript: str):
    trace = agent.run(transcript)
    eval_result = evaluate_trace(trace)
    feedback = build_feedback_plan([eval_result])

    trace_rows = [
        {"step": step["step"], "decision": step["decision"], "details": step["details"]}
        for step in trace.steps
    ]

    return (
        trace.response,
        "ESCALATE" if trace.escalation_required else "HANDLE IN AGENT",
        eval_result.overall_score,
        eval_result.severity,
        eval_result.failure_type or "none",
        pd.DataFrame(trace_rows),
        pd.DataFrame([eval_result.to_dict()]),
        feedback,
    )


def run_batch(sample_size: int):
    calls = generate_synthetic_calls(sample_size)
    traces = [agent.run(call.transcript, call_id=call.call_id, expected_intent=call.expected_intent) for call in calls]
    evals = [evaluate_trace(trace, expected=call) for trace, call in zip(traces, calls)]
    clusters = cluster_failures(evals)
    feedback = build_feedback_plan(evals)

    eval_df = pd.DataFrame([item.to_dict() for item in evals])
    cluster_df = pd.DataFrame([cluster.to_dict() for cluster in clusters])
    return eval_df, cluster_df, feedback


with gr.Blocks(title="Sage AI Reliability Lab") as demo:
    gr.Markdown(
        """
        # Sage AI Reliability Lab

        A local, API-key-free simulation of a healthcare voice-agent reliability platform:
        live agent routing, safety checks, automated evaluation, failure clustering, and feedback recommendations.
        """
    )

    with gr.Tab("Live Agent Simulator"):
        transcript = gr.Textbox(
            label="Patient transcript",
            lines=7,
            value=DEFAULT_CALLS[0].transcript,
        )
        run_button = gr.Button("Run agent workflow", variant="primary")

        with gr.Row():
            response = gr.Textbox(label="Agent response", lines=5)
            decision = gr.Textbox(label="Routing decision")

        with gr.Row():
            score = gr.Number(label="Reliability score")
            severity = gr.Textbox(label="Severity")
            failure = gr.Textbox(label="Failure type")

        trace_table = gr.Dataframe(label="Conversation trace")
        eval_table = gr.Dataframe(label="Evaluation record")
        feedback_box = gr.Textbox(label="Feedback recommendation", lines=8)

        run_button.click(
            run_single_call,
            inputs=[transcript],
            outputs=[response, decision, score, severity, failure, trace_table, eval_table, feedback_box],
        )

    with gr.Tab("Batch Evaluation"):
        sample_size = gr.Slider(5, 50, value=15, step=1, label="Synthetic calls")
        batch_button = gr.Button("Run synthetic evaluation", variant="primary")
        evals_table = gr.Dataframe(label="Evaluation results")
        cluster_table = gr.Dataframe(label="Recurring failure clusters")
        batch_feedback = gr.Textbox(label="Feedback plan", lines=10)
        batch_button.click(run_batch, inputs=[sample_size], outputs=[evals_table, cluster_table, batch_feedback])

    with gr.Tab("Interview Narrative"):
        gr.Markdown(
            """
            ## How to explain this project

            "I built a responsible healthcare voice-agent reliability lab. The system simulates patient conversations, routes them through a care-navigation workflow, applies safety and escalation checks, stores a full decision trace, evaluates quality, clusters recurring failures, and turns those failures into feedback recommendations and regression cases."

            ## What this demonstrates

            - Production agent orchestration
            - Human-in-the-loop quality thinking
            - Failure taxonomy
            - Evaluation pipelines
            - Safety and escalation guardrails
            - Synthetic data generation
            - Feedback-loop automation
            - Hugging Face deployment readiness
            """
        )


if __name__ == "__main__":
    demo.launch()

