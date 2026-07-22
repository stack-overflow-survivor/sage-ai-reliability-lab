from __future__ import annotations

from collections import Counter, defaultdict

from sklearn.cluster import KMeans
from sklearn.feature_extraction.text import TfidfVectorizer

from .models import EvaluationResult, FailureCluster


def cluster_failures(evals: list[EvaluationResult], max_clusters: int = 4) -> list[FailureCluster]:
    failures = [item for item in evals if item.failure_type]
    if not failures:
        return []

    if len(failures) < 3:
        return [_fallback_cluster(failures, "CLUSTER-1")]

    texts = [f"{item.failure_type} {item.failure_reason} {item.intent} {item.workflow}" for item in failures]
    distinct_texts = len(set(texts))
    n_clusters = min(max_clusters, len(failures), distinct_texts)
    if n_clusters < 2:
        return [_fallback_cluster(failures, "CLUSTER-1")]
    vectors = TfidfVectorizer(stop_words="english").fit_transform(texts)
    labels = KMeans(n_clusters=n_clusters, n_init="auto", random_state=42).fit_predict(vectors)

    grouped: dict[int, list[EvaluationResult]] = defaultdict(list)
    for label, item in zip(labels, failures):
        grouped[int(label)].append(item)

    clusters = []
    for idx, items in grouped.items():
        clusters.append(_fallback_cluster(items, f"CLUSTER-{idx + 1}"))

    return sorted(clusters, key=lambda c: (-c.count, c.severity))


def _fallback_cluster(items: list[EvaluationResult], cluster_id: str) -> FailureCluster:
    failure_counts = Counter(item.failure_type or "unknown" for item in items)
    severity_counts = Counter(item.severity for item in items)
    dominant_failure = failure_counts.most_common(1)[0][0]
    dominant_severity = severity_counts.most_common(1)[0][0]
    examples = ", ".join(item.call_id for item in items[:5])
    summary = f"{dominant_failure} recurring across {len(items)} call(s); inspect {examples}."
    return FailureCluster(
        cluster_id=cluster_id,
        count=len(items),
        dominant_failure_type=dominant_failure,
        severity=dominant_severity,
        summary=summary,
        example_call_ids=examples,
    )
