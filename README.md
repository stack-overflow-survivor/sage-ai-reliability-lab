---
title: Sage AI Reliability Lab
emoji: 🩺
colorFrom: blue
colorTo: green
sdk: gradio
sdk_version: 5.49.1
app_file: app.py
pinned: false
---

# Sage AI Reliability Lab

Simulates a healthcare voice agent loop with safety checks, traces, evaluation, and failure clustering.

**Status:** Working prototype | **Stack:** Python, Gradio, Plotly | **Run:** `python app.py`

[Architecture](#system-architecture) · [Quickstart](#quickstart)

The app simulates the production loop behind a care navigation voice agent:

1. Ingest a patient conversation.
2. Route it through an agent workflow.
3. Apply safety and escalation checks.
4. Save a full decision trace.
5. Evaluate the conversation across reliability dimensions.
6. Cluster recurring failures.
7. Generate feedback recommendations and regression cases.

This version runs locally without external API keys. The model layer is deterministic so the project can be tested, explained, and deployed safely. Later, the `ModelClient` interface can be connected to OpenAI, Claude, a local voice model, or Langflow API execution.

## Why This Project Matters

Production AI agents fail in layers: transcription, intent detection, retrieval, reasoning, tools, orchestration, safety, and escalation. This project demonstrates the reliability platform around an agent, not just the agent itself.

Interview positioning:

> The live agent helps the current patient. The feedback system makes the next thousand calls better.

## System Architecture

```text
Patient transcript
-> PHI redaction
-> Intent detection
-> Workflow routing
-> Protocol retrieval
-> Tool simulation
-> Response generation
-> Safety check
-> Escalation decision
-> Conversation trace
-> Automated evaluation
-> Failure clustering
-> Human feedback recommendations
-> Regression case generation
```

## Quickstart

```bash
cd sage-ai-reliability-lab
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pytest -q
python app.py
```

Then open the local Gradio URL printed in the terminal.

## Hugging Face Spaces

This repository is structured for a Gradio Space:

* `app.py`
* `requirements.txt`
* `README.md` with Space metadata
* `src/sage_reliability_lab`

When you are ready:

```bash
git init
git add .
git commit -m "Build healthcare AI reliability lab"
git remote add origin https://huggingface.co/spaces/<username>/<space-name>
git push -u origin main
```

Add API keys later as Hugging Face Space secrets, not hardcoded files.

## Langflow

The `langflow/` folder contains a blueprint for reproducing the same flow visually in Langflow:

* `sage_voice_agent_flow.blueprint.json`
* `sage_feedback_loop_flow.blueprint.json`

Use them as implementation maps. The Python app is the source of truth for local testing.

Built by Aravind Kumar. More systems at github.com/stack-overflow-survivor

Part of a public AI engineering portfolio covering serving, agents, retrieval, and evaluation.
