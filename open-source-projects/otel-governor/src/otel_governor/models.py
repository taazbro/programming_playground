from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class TelemetryRecord:
    kind: str
    name: str
    timestamp: str
    attributes: dict[str, object]
    value: float | None = None


@dataclass(frozen=True)
class ProcessedRecord:
    record: TelemetryRecord
    dropped: bool
    redacted_fields: list[str]
    cardinality_dropped_fields: list[str]


@dataclass(frozen=True)
class GovernanceReport:
    input_records: int
    emitted_records: int
    dropped_records: int
    redacted_fields_total: int
    cardinality_events_total: int
    estimated_cost_usd: float
