from otel_governor.engine import apply_policies
from otel_governor.policies import PolicyConfig, SamplingRule


def test_redaction_and_cardinality_limit() -> None:
    policy = PolicyConfig(
        cardinality_limits={"user_id": 1},
        pii_patterns=["[A-Z0-9._%+-]+@[A-Z0-9.-]+\\.[A-Z]{2,}"],
        sampling_rules=[],
        cost_per_mb_usd=0.1,
    )

    rows = [
        {
            "kind": "span",
            "name": "http.request",
            "timestamp": "2026-03-10T00:00:00Z",
            "attributes": {"user_id": "u1", "email": "alice@example.com"},
        },
        {
            "kind": "span",
            "name": "http.request",
            "timestamp": "2026-03-10T00:00:01Z",
            "attributes": {"user_id": "u2", "email": "bob@example.com"},
        },
    ]

    output, report = apply_policies(rows, policy)
    assert report.redacted_fields_total >= 2
    assert output[1]["attributes"]["user_id"] == "[CARDINALITY_DROPPED]"


def test_sampling_can_drop_records() -> None:
    policy = PolicyConfig(
        cardinality_limits={},
        pii_patterns=[],
        sampling_rules=[SamplingRule(name_pattern="healthcheck", keep_ratio=0.0)],
        cost_per_mb_usd=0.1,
    )
    rows = [
        {
            "kind": "span",
            "name": "service.healthcheck",
            "timestamp": "2026-03-10T00:00:00Z",
            "attributes": {"trace_id": "abc"},
        }
    ]

    output, report = apply_policies(rows, policy)
    assert not output
    assert report.dropped_records == 1
