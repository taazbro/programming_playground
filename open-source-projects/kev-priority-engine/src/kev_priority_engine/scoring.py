from __future__ import annotations

from .models import Asset, Finding, ScoredFinding


def _severity(score: float) -> str:
    if score >= 85:
        return "critical"
    if score >= 70:
        return "high"
    if score >= 45:
        return "medium"
    return "low"


def score_finding(
    finding: Finding,
    asset: Asset,
    in_kev: bool,
    epss: float,
) -> ScoredFinding:
    base_cvss = (finding.cvss / 10.0) if finding.cvss is not None else 0.5
    kev_component = 1.0 if in_kev else 0.0
    exposure_component = 1.0 if asset.internet_exposed else 0.0
    reachable_component = 1.0 if finding.reachable else 0.0
    aging_component = min(finding.days_open / 180.0, 1.0)

    raw_score = (
        0.24 * base_cvss
        + 0.26 * epss
        + 0.22 * max(0.0, min(asset.criticality, 1.0))
        + 0.12 * kev_component
        + 0.08 * reachable_component
        + 0.05 * exposure_component
        + 0.03 * aging_component
    )
    score = round(raw_score * 100.0, 2)

    rationale = (
        f"cvss={base_cvss:.2f}, epss={epss:.2f}, asset_criticality={asset.criticality:.2f}, "
        f"kev={int(in_kev)}, reachable={int(finding.reachable)}, "
        f"internet_exposed={int(asset.internet_exposed)}, days_open={finding.days_open}"
    )

    return ScoredFinding(
        finding=finding,
        asset=asset,
        score=score,
        severity=_severity(score),
        in_kev=in_kev,
        epss=round(epss, 4),
        rationale=rationale,
    )
