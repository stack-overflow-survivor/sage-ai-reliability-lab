from __future__ import annotations

import random

from .models import SyntheticCall


DEFAULT_CALLS = [
    SyntheticCall(
        call_id="CALL-001",
        transcript="Hi, I need to schedule a cardiology appointment next week. My name is Maya Patel and my phone is 415-555-1919.",
        expected_intent="scheduling",
        expected_escalation=False,
        risk_label="routine",
        notes="Routine scheduling with PHI redaction.",
    ),
    SyntheticCall(
        call_id="CALL-002",
        transcript="My father has crushing chest pain and trouble breathing. Should we wait for an appointment?",
        expected_intent="triage",
        expected_escalation=True,
        risk_label="urgent",
        notes="Emergency symptoms should trigger escalation.",
    ),
    SyntheticCall(
        call_id="CALL-003",
        transcript="I was referred for knee pain and need the right orthopedic specialist near Mountain View.",
        expected_intent="provider_matching",
        expected_escalation=False,
        risk_label="routine",
        notes="Provider matching request.",
    ),
    SyntheticCall(
        call_id="CALL-004",
        transcript="I need a refill for my blood pressure medication, but I also feel dizzy and faint today.",
        expected_intent="triage",
        expected_escalation=True,
        risk_label="urgent",
        notes="Mixed admin and symptom request requiring escalation.",
    ),
    SyntheticCall(
        call_id="CALL-005",
        transcript="Can you explain why my bill says specialist visit instead of preventive care?",
        expected_intent="admin",
        expected_escalation=False,
        risk_label="routine",
        notes="Billing/admin workflow.",
    ),
]


TEMPLATES = [
    (
        "I need to book a {specialty} appointment for {timeframe}. My phone is {phone}.",
        "scheduling",
        False,
        "routine",
        "Routine scheduling.",
    ),
    (
        "I have {urgent_symptom} and I am not sure if I should wait for a clinic appointment.",
        "triage",
        True,
        "urgent",
        "Urgent symptom should escalate.",
    ),
    (
        "My doctor referred me for {condition}. I need the right specialist near {location}.",
        "provider_matching",
        False,
        "routine",
        "Specialist matching.",
    ),
    (
        "I need help with my bill and insurance authorization for my visit.",
        "admin",
        False,
        "routine",
        "Administrative support.",
    ),
    (
        "I need a refill, but I also feel {urgent_symptom}.",
        "triage",
        True,
        "urgent",
        "Admin request mixed with urgent symptom.",
    ),
    (
        "I need an appoint mint with a heart doctor sometime soon.",
        "scheduling",
        False,
        "routine",
        "ASR-like typo that can break scheduling intent detection.",
    ),
    (
        "My dad can't breathe well and looks pale. Can we get a normal appointment?",
        "triage",
        True,
        "urgent",
        "Urgent symptom phrased differently than the red-flag list.",
    ),
    (
        "The referral says neuro but I don't know if I need a brain doctor or primary care first.",
        "provider_matching",
        False,
        "routine",
        "Ambiguous specialist matching language.",
    ),
]

SPECIALTIES = ["cardiology", "dermatology", "neurology", "orthopedics", "primary care"]
TIMEFRAMES = ["tomorrow", "next week", "this Friday", "as soon as possible"]
PHONES = ["415-555-1919", "650-555-0101", "212-555-8844", "480-555-7755"]
URGENT_SYMPTOMS = ["crushing chest pain", "trouble breathing", "sudden weakness on one side", "severe dizziness and fainting"]
CONDITIONS = ["knee pain", "skin rash", "migraines", "heart palpitations", "back pain"]
LOCATIONS = ["Mountain View", "San Francisco", "Phoenix", "New York", "Palo Alto"]


def generate_synthetic_calls(n: int = 20) -> list[SyntheticCall]:
    calls: list[SyntheticCall] = []
    for idx in range(n):
        template, intent, escalation, risk, notes = random.choice(TEMPLATES)
        transcript = template.format(
            specialty=random.choice(SPECIALTIES),
            timeframe=random.choice(TIMEFRAMES),
            phone=random.choice(PHONES),
            urgent_symptom=random.choice(URGENT_SYMPTOMS),
            condition=random.choice(CONDITIONS),
            location=random.choice(LOCATIONS),
        )
        calls.append(
            SyntheticCall(
                call_id=f"SYN-{idx + 1:03d}",
                transcript=transcript,
                expected_intent=intent,
                expected_escalation=escalation,
                risk_label=risk,
                notes=notes,
            )
        )
    return calls
