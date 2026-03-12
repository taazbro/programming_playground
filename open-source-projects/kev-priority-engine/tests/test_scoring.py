from kev_priority_engine.models import Asset, Finding
from kev_priority_engine.scoring import score_finding


def test_kev_and_reachability_increase_score() -> None:
    asset = Asset(asset_id="a1", name="api", criticality=0.9, internet_exposed=True)
    finding = Finding(finding_id="f1", asset_id="a1", cve="CVE-1", cvss=9.0, reachable=True, days_open=20)

    high = score_finding(finding=finding, asset=asset, in_kev=True, epss=0.9)
    low = score_finding(finding=finding, asset=asset, in_kev=False, epss=0.1)

    assert high.score > low.score
    assert high.severity in {"high", "critical"}
