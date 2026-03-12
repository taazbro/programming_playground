from __future__ import annotations

import hashlib
import json
import re
from dataclasses import asdict

from .models import GovernanceReport, ProcessedRecord, TelemetryRecord
from .policies import PolicyConfig, compile_pii_patterns


def _parse_record(row: dict) -> TelemetryRecord:
    return TelemetryRecord(
        kind=row.get("kind", "span"),
        name=row.get("name", "unknown"),
        timestamp=row.get("timestamp", ""),
        attributes=dict(row.get("attributes", {})),
        value=float(row["value"]) if row.get("value") is not None else None,
    )


def _should_keep(record: TelemetryRecord, policy: PolicyConfig) -> bool:
    for rule in policy.sampling_rules:
        if re.search(rule.name_pattern, record.name):
            key = f"{record.name}:{record.attributes.get('trace_id', '')}"
            digest = hashlib.sha256(key.encode("utf-8")).hexdigest()
            bucket = int(digest[:8], 16) % 10000
            return bucket < int(rule.keep_ratio * 10000)
    return True


def _redact_value(value: object, pii_patterns: list[re.Pattern[str]]) -> tuple[object, bool]:
    if not isinstance(value, str):
        return value, False

    redacted = value
    changed = False
    for pattern in pii_patterns:
        if pattern.search(redacted):
            redacted = pattern.sub("[REDACTED]", redacted)
            changed = True
    return redacted, changed


def apply_policies(records: list[dict], policy: PolicyConfig) -> tuple[list[dict], GovernanceReport]:
    pii_patterns = compile_pii_patterns(policy.pii_patterns)

    cardinality_state: dict[str, set[str]] = {key: set() for key in policy.cardinality_limits}
    output_rows: list[dict] = []

    redacted_fields_total = 0
    cardinality_events_total = 0
    dropped_records = 0

    for row in records:
        record = _parse_record(row)

        if not _should_keep(record, policy):
            dropped_records += 1
            continue

        mutable = asdict(record)
        attributes: dict[str, object] = dict(mutable["attributes"])

        redacted_fields: list[str] = []
        cardinality_dropped_fields: list[str] = []

        for key, raw_value in list(attributes.items()):
            value, changed = _redact_value(raw_value, pii_patterns)
            if changed:
                redacted_fields.append(key)
                redacted_fields_total += 1
            attributes[key] = value

            limit = policy.cardinality_limits.get(key)
            if limit is not None:
                value_token = str(attributes[key])
                seen = cardinality_state.setdefault(key, set())
                if value_token not in seen and len(seen) >= limit:
                    attributes[key] = "[CARDINALITY_DROPPED]"
                    cardinality_dropped_fields.append(key)
                    cardinality_events_total += 1
                else:
                    seen.add(value_token)

        processed = ProcessedRecord(
            record=TelemetryRecord(
                kind=record.kind,
                name=record.name,
                timestamp=record.timestamp,
                attributes=attributes,
                value=record.value,
            ),
            dropped=False,
            redacted_fields=redacted_fields,
            cardinality_dropped_fields=cardinality_dropped_fields,
        )
        output_rows.append(asdict(processed.record))

    raw_bytes = len(json.dumps(output_rows, separators=(",", ":")).encode("utf-8"))
    size_mb = raw_bytes / (1024 * 1024)
    report = GovernanceReport(
        input_records=len(records),
        emitted_records=len(output_rows),
        dropped_records=dropped_records,
        redacted_fields_total=redacted_fields_total,
        cardinality_events_total=cardinality_events_total,
        estimated_cost_usd=round(size_mb * policy.cost_per_mb_usd, 6),
    )
    return output_rows, report
