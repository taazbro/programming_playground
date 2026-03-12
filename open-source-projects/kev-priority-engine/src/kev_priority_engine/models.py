from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Asset:
    asset_id: str
    name: str
    criticality: float
    internet_exposed: bool
    business_owner: str = "unknown"


@dataclass(frozen=True)
class Finding:
    finding_id: str
    asset_id: str
    cve: str
    cvss: float | None = None
    reachable: bool = False
    days_open: int = 0


@dataclass(frozen=True)
class ScoredFinding:
    finding: Finding
    asset: Asset
    score: float
    severity: str
    in_kev: bool
    epss: float
    rationale: str
