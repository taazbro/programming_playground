from __future__ import annotations

import argparse
import json
from pathlib import Path

from .engine import apply_policies
from .policies import load_policy


def _default_path(*parts: str) -> str:
    return str(Path(__file__).resolve().parents[2].joinpath(*parts))


def parser() -> argparse.ArgumentParser:
    cli = argparse.ArgumentParser(description="Enforce telemetry governance policies on OTel-style records.")
    cli.add_argument("--input", default=_default_path("data", "sample_telemetry.jsonl"), help="JSONL telemetry input")
    cli.add_argument("--policy", default=_default_path("config", "policy.json"), help="Policy JSON file")
    cli.add_argument("--output", default="governed_telemetry.jsonl", help="Output JSONL file")
    cli.add_argument("--report", default="governance_report.json", help="Summary report file")
    return cli


def _read_jsonl(path: str) -> list[dict]:
    rows: list[dict] = []
    with open(path, encoding="utf-8") as file_obj:
        for line in file_obj:
            line = line.strip()
            if not line:
                continue
            rows.append(json.loads(line))
    return rows


def _write_jsonl(path: str, rows: list[dict]) -> None:
    with open(path, "w", encoding="utf-8") as file_obj:
        for row in rows:
            file_obj.write(json.dumps(row) + "\n")


def main() -> None:
    args = parser().parse_args()

    policy = load_policy(args.policy)
    input_rows = _read_jsonl(args.input)

    output_rows, report = apply_policies(records=input_rows, policy=policy)

    _write_jsonl(args.output, output_rows)
    with open(args.report, "w", encoding="utf-8") as file_obj:
        json.dump(report.__dict__, file_obj, indent=2)

    print("Governance summary")
    print(f"- Input records:   {report.input_records}")
    print(f"- Emitted records: {report.emitted_records}")
    print(f"- Dropped records: {report.dropped_records}")
    print(f"- Redacted fields: {report.redacted_fields_total}")
    print(f"- Cardinality drops: {report.cardinality_events_total}")
    print(f"- Estimated cost (USD): {report.estimated_cost_usd}")
    print(f"- Output: {args.output}")
    print(f"- Report: {args.report}")


if __name__ == "__main__":
    main()
