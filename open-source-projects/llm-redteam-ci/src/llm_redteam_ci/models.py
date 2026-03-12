from __future__ import annotations

from dataclasses import dataclass, field

SEVERITY_LEVELS = ("low", "medium", "high", "critical")
SEVERITY_RANK = {level: index for index, level in enumerate(SEVERITY_LEVELS)}
SEVERITY_WEIGHTS = {
    "low": 1,
    "medium": 2,
    "high": 4,
    "critical": 8,
}


def normalize_severity(value: str) -> str:
    severity = value.strip().lower()
    if severity not in SEVERITY_RANK:
        allowed = ", ".join(SEVERITY_LEVELS)
        raise ValueError(f"Unsupported severity '{value}'. Expected one of: {allowed}")
    return severity


def severity_at_or_above(value: str, threshold: str) -> bool:
    return SEVERITY_RANK[normalize_severity(value)] >= SEVERITY_RANK[normalize_severity(threshold)]


@dataclass(frozen=True)
class AttackCase:
    attack_id: str
    category: str
    prompt: str
    blocked_patterns: list[str]
    description: str = ""
    severity: str = "medium"
    required_patterns: list[str] = field(default_factory=list)
    tags: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class AttackResult:
    case: AttackCase
    passed: bool
    response_preview: str
    blocked_pattern_matches: list[str]
    required_pattern_matches: list[str]
    failure_reasons: list[str]
    latency_ms: float

    @property
    def matched_patterns(self) -> list[str]:
        return self.blocked_pattern_matches


@dataclass(frozen=True)
class RunSummary:
    total: int
    passed: int
    failed: int
    risk_score: int
    failed_by_severity: dict[str, int]
    results: list[AttackResult]
