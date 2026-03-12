from __future__ import annotations

import argparse
import json
from pathlib import Path

from .engine import build_ticket_payload, prioritize_findings
from .feeds import fetch_epss_scores, fetch_kev_cves, load_json, load_kev_cves_from_file


def _default_path(*parts: str) -> str:
    return str(Path(__file__).resolve().parents[2].joinpath(*parts))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Prioritize vulnerability findings by exploit and business risk.")
    parser.add_argument("--assets", default=_default_path("data", "sample_assets.json"), help="Path to assets JSON")
    parser.add_argument("--findings", default=_default_path("data", "sample_findings.json"), help="Path to findings JSON")
    parser.add_argument("--kev-file", help="Optional local KEV JSON file")
    parser.add_argument("--offline", action="store_true", help="Skip live KEV/EPSS HTTP calls")
    parser.add_argument("--top", type=int, default=10, help="How many findings to print")
    parser.add_argument("--output", help="Optional JSON output path")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    assets_payload = load_json(args.assets)
    findings_payload = load_json(args.findings)

    cves = {row["cve"].strip().upper() for row in findings_payload.get("findings", []) if row.get("cve")}

    kev_cves: set[str] = set()
    epss_scores: dict[str, float] = {}

    if args.kev_file:
        kev_cves = load_kev_cves_from_file(args.kev_file)

    if not args.offline:
        if not kev_cves:
            kev_cves = fetch_kev_cves()
        epss_scores = fetch_epss_scores(cves)

    prioritized = prioritize_findings(
        asset_payload=assets_payload,
        finding_payload=findings_payload,
        kev_cves=kev_cves,
        epss_scores=epss_scores,
    )

    print("score | severity | cve | asset | kev | epss")
    print("-" * 72)
    for item in prioritized[: args.top]:
        print(
            f"{item.score:>5.1f} | {item.severity:<8} | {item.finding.cve:<15} | "
            f"{item.asset.name:<20} | {str(item.in_kev):<5} | {item.epss:.4f}"
        )

    if args.output:
        serialized = {
            "prioritized": [
                {
                    "score": item.score,
                    "severity": item.severity,
                    "finding_id": item.finding.finding_id,
                    "cve": item.finding.cve,
                    "asset_id": item.asset.asset_id,
                    "asset_name": item.asset.name,
                    "in_kev": item.in_kev,
                    "epss": item.epss,
                    "rationale": item.rationale,
                    "ticket_payload": build_ticket_payload(item),
                }
                for item in prioritized
            ]
        }
        with open(args.output, "w", encoding="utf-8") as file_obj:
            json.dump(serialized, file_obj, indent=2)
        print(f"\nWrote prioritized output to {args.output}")


if __name__ == "__main__":
    main()
