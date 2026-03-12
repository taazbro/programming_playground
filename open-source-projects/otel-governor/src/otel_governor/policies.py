from __future__ import annotations

import json
import re
from dataclasses import dataclass


@dataclass(frozen=True)
class SamplingRule:
    name_pattern: str
    keep_ratio: float


@dataclass(frozen=True)
class PolicyConfig:
    cardinality_limits: dict[str, int]
    pii_patterns: list[str]
    sampling_rules: list[SamplingRule]
    cost_per_mb_usd: float


def load_policy(path: str) -> PolicyConfig:
    with open(path, encoding="utf-8") as file_obj:
        payload = json.load(file_obj)

    sampling_rules = [
        SamplingRule(name_pattern=item["name_pattern"], keep_ratio=float(item["keep_ratio"]))
        for item in payload.get("sampling_rules", [])
    ]

    return PolicyConfig(
        cardinality_limits={key: int(value) for key, value in payload.get("cardinality_limits", {}).items()},
        pii_patterns=list(payload.get("pii_patterns", [])),
        sampling_rules=sampling_rules,
        cost_per_mb_usd=float(payload.get("cost_per_mb_usd", 0.05)),
    )


def compile_pii_patterns(patterns: list[str]) -> list[re.Pattern[str]]:
    return [re.compile(pattern, flags=re.IGNORECASE) for pattern in patterns]
