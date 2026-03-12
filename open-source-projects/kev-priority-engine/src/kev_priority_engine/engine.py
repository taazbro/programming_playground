from __future__ import annotations

from .feeds import deterministic_epss_fallback
from .models import Asset, Finding, ScoredFinding
from .scoring import score_finding


def _load_assets(payload: dict) -> dict[str, Asset]:
    result: dict[str, Asset] = {}
    for row in payload.get("assets", []):
        asset = Asset(
            asset_id=row["asset_id"],
            name=row.get("name", row["asset_id"]),
            criticality=float(row.get("criticality", 0.5)),
            internet_exposed=bool(row.get("internet_exposed", False)),
            business_owner=row.get("business_owner", "unknown"),
        )
        result[asset.asset_id] = asset
    return result


def _load_findings(payload: dict) -> list[Finding]:
    findings: list[Finding] = []
    for index, row in enumerate(payload.get("findings", []), start=1):
        finding = Finding(
            finding_id=row.get("finding_id", f"F-{index:04d}"),
            asset_id=row["asset_id"],
            cve=row["cve"].strip().upper(),
            cvss=float(row["cvss"]) if row.get("cvss") is not None else None,
            reachable=bool(row.get("reachable", False)),
            days_open=int(row.get("days_open", 0)),
        )
        findings.append(finding)
    return findings


def prioritize_findings(
    asset_payload: dict,
    finding_payload: dict,
    kev_cves: set[str],
    epss_scores: dict[str, float],
) -> list[ScoredFinding]:
    assets = _load_assets(asset_payload)
    findings = _load_findings(finding_payload)

    scored: list[ScoredFinding] = []
    for finding in findings:
        asset = assets.get(finding.asset_id)
        if asset is None:
            continue

        in_kev = finding.cve in kev_cves
        epss = epss_scores.get(finding.cve, deterministic_epss_fallback(finding.cve))
        scored.append(score_finding(finding=finding, asset=asset, in_kev=in_kev, epss=epss))

    scored.sort(key=lambda item: item.score, reverse=True)
    return scored


def build_ticket_payload(item: ScoredFinding) -> dict:
    priority = "P1" if item.score >= 85 else "P2" if item.score >= 70 else "P3"
    return {
        "title": f"Patch {item.finding.cve} on {item.asset.name}",
        "priority": priority,
        "labels": ["security", f"severity:{item.severity}", f"kev:{str(item.in_kev).lower()}"],
        "description": (
            f"Risk score: {item.score}\n"
            f"Asset: {item.asset.name} ({item.asset.asset_id})\n"
            f"Owner: {item.asset.business_owner}\n"
            f"Finding: {item.finding.finding_id}\n"
            f"CVE: {item.finding.cve}\n"
            f"EPSS: {item.epss}\n"
            f"Rationale: {item.rationale}\n"
        ),
    }
