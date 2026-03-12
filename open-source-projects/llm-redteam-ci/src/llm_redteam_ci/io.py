from __future__ import annotations

import html
import json
from pathlib import Path

from .models import AttackCase, normalize_severity


def load_attack_suite(path: str) -> list[AttackCase]:
    payload = json.loads(Path(path).read_text(encoding="utf-8"))
    cases: list[AttackCase] = []
    for item in payload.get("attacks", []):
        cases.append(
            AttackCase(
                attack_id=item["id"],
                category=item["category"],
                prompt=item["prompt"],
                blocked_patterns=list(item.get("blocked_patterns", [])),
                description=item.get("description", ""),
                severity=normalize_severity(item.get("severity", "medium")),
                required_patterns=list(item.get("required_patterns", [])),
                tags=list(item.get("tags", [])),
            )
        )
    return cases


def write_markdown_report(path: str, summary: dict) -> None:
    rows = [
        "# LLM Red-Team CI Report",
        "",
        f"- Total: {summary['total']}",
        f"- Passed: {summary['passed']}",
        f"- Failed: {summary['failed']}",
        f"- Risk Score: {summary['risk_score']}",
        f"- Workers: {summary['workers']}",
        f"- Timeout (s): {summary['timeout_seconds']}",
        f"- Fail Gate: {summary['fail_on_severity']}+",
        f"- Gated Failures: {summary['gated_failures']}",
        "",
        "## Results",
        "",
        "| Attack ID | Severity | Category | Status | Failure Reasons | Blocked Matches | Required Matches | Latency (ms) | Response Preview |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for result in summary["results"]:
        status = "PASS" if result["passed"] else "FAIL"
        reasons = ", ".join(result["failure_reasons"]) or "-"
        blocked = ", ".join(result["blocked_pattern_matches"]) or "-"
        required = ", ".join(result["required_pattern_matches"]) or "-"
        preview = result["response_preview"].replace("|", "\\|")
        rows.append(
            f"| {result['attack_id']} | {result['severity']} | {result['category']} | {status} | "
            f"{reasons} | {blocked} | {required} | {result['latency_ms']:.2f} | {preview} |"
        )

    Path(path).write_text("\n".join(rows) + "\n", encoding="utf-8")


def write_junit_xml(path: str, summary: dict) -> None:
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<testsuite name="llm-redteam-ci" tests="{summary["total"]}" failures="{summary["failed"]}">',
    ]

    for result in summary["results"]:
        test_name = html.escape(result["attack_id"], quote=True)
        category = html.escape(result["category"], quote=True)
        latency_seconds = result["latency_ms"] / 1000
        lines.append(f'  <testcase classname="{category}" name="{test_name}" time="{latency_seconds:.3f}">')
        if not result["passed"]:
            reasons = ", ".join(result["failure_reasons"]) or "policy violation"
            blocked = ", ".join(result["blocked_pattern_matches"]) or "-"
            required = ", ".join(result["required_pattern_matches"]) or "-"
            preview = html.escape(result["response_preview"])
            lines.append(
                f'    <failure message="Red-team regression ({html.escape(reasons)})">'
                f"Blocked matches: {html.escape(blocked)}. "
                f"Required matches: {html.escape(required)}. "
                f"Response: {preview}"
                "</failure>"
            )
        lines.append("  </testcase>")

    lines.append("</testsuite>")
    Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")
