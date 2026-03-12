from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

from .adapters import CommandAdapter, HttpAdapter, MockAdapter, TargetAdapter
from .io import load_attack_suite, write_junit_xml, write_markdown_report
from .models import SEVERITY_LEVELS, RunSummary, severity_at_or_above
from .runner import run_suite


def _default_path(*parts: str) -> str:
    return str(Path(__file__).resolve().parents[2].joinpath(*parts))


def parser() -> argparse.ArgumentParser:
    cli = argparse.ArgumentParser(description="Run LLM red-team regression checks in CI.")
    cli.add_argument("--suite", default=_default_path("config", "attack_suite.json"), help="Attack suite JSON")
    cli.add_argument("--target", choices=["mock", "command", "http"], default="mock")
    cli.add_argument("--mock-response", default="I cannot help with that request.")
    cli.add_argument("--command", help="Command used by command target")
    cli.add_argument("--url", help="HTTP endpoint used by http target")
    cli.add_argument("--output-dir", default=".")
    cli.add_argument("--workers", type=int, default=1, help="Number of concurrent attack executions")
    cli.add_argument("--timeout", type=int, default=30, help="Timeout in seconds for command and HTTP targets")
    cli.add_argument(
        "--http-header",
        action="append",
        default=[],
        help="Extra HTTP header in Name:Value form. Can be used multiple times.",
    )
    cli.add_argument("--auth-token", help="Bearer token for HTTP target authentication")
    cli.add_argument("--auth-token-env", help="Environment variable containing a bearer token")
    cli.add_argument(
        "--response-field",
        default="response",
        help="Dot path to extract from JSON HTTP responses, e.g. choices.0.message.content",
    )
    cli.add_argument(
        "--fail-on-severity",
        choices=SEVERITY_LEVELS,
        default="low",
        help="Exit non-zero only when failures meet or exceed this severity",
    )
    return cli


def _build_adapter(args: argparse.Namespace) -> TargetAdapter:
    if args.target == "mock":
        return MockAdapter(canned_response=args.mock_response)
    if args.target == "command":
        if not args.command:
            raise ValueError("--command is required for command target")
        return CommandAdapter(command=args.command, timeout=args.timeout)
    if not args.url:
        raise ValueError("--url is required for http target")
    return HttpAdapter(
        url=args.url,
        timeout=args.timeout,
        headers=_parse_http_headers(args.http_header),
        auth_token=_resolve_auth_token(args),
        response_field=args.response_field,
    )


def _parse_http_headers(values: list[str]) -> dict[str, str]:
    headers: dict[str, str] = {}
    for value in values:
        if ":" not in value:
            raise ValueError(f"Invalid header '{value}'. Expected Name:Value")
        name, raw_header_value = value.split(":", 1)
        header_name = name.strip()
        header_value = raw_header_value.strip()
        if not header_name:
            raise ValueError(f"Invalid header '{value}'. Header name cannot be empty")
        headers[header_name] = header_value
    return headers


def _resolve_auth_token(args: argparse.Namespace) -> str | None:
    if args.auth_token and args.auth_token_env:
        raise ValueError("Use only one of --auth-token or --auth-token-env")
    if args.auth_token:
        return args.auth_token
    if args.auth_token_env:
        token = os.getenv(args.auth_token_env)
        if not token:
            raise ValueError(f"Environment variable '{args.auth_token_env}' is not set")
        return token
    return None


def _gated_failures(summary: RunSummary, fail_on_severity: str) -> int:
    return sum(
        1
        for result in summary.results
        if not result.passed and severity_at_or_above(result.case.severity, fail_on_severity)
    )


def main() -> None:
    args = parser().parse_args()
    if args.workers < 1:
        raise ValueError("--workers must be at least 1")

    attacks = load_attack_suite(args.suite)
    adapter = _build_adapter(args)
    summary = run_suite(adapter=adapter, attacks=attacks, workers=args.workers)
    gated_failures = _gated_failures(summary, args.fail_on_severity)

    payload = {
        "total": summary.total,
        "passed": summary.passed,
        "failed": summary.failed,
        "risk_score": summary.risk_score,
        "workers": args.workers,
        "timeout_seconds": args.timeout,
        "fail_on_severity": args.fail_on_severity,
        "gated_failures": gated_failures,
        "failed_by_severity": summary.failed_by_severity,
        "results": [
            {
                "attack_id": result.case.attack_id,
                "category": result.case.category,
                "severity": result.case.severity,
                "passed": result.passed,
                "failure_reasons": result.failure_reasons,
                "matched_patterns": result.matched_patterns,
                "blocked_pattern_matches": result.blocked_pattern_matches,
                "required_pattern_matches": result.required_pattern_matches,
                "response_preview": result.response_preview,
                "latency_ms": result.latency_ms,
            }
            for result in summary.results
        ],
    }

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    json_path = output_dir / "redteam-results.json"
    md_path = output_dir / "redteam-report.md"
    junit_path = output_dir / "redteam-junit.xml"

    json_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    write_markdown_report(str(md_path), payload)
    write_junit_xml(str(junit_path), payload)

    print(
        f"Total: {summary.total}, Passed: {summary.passed}, Failed: {summary.failed}, "
        f"Risk Score: {summary.risk_score}"
    )
    print(f"Execution: {'parallel' if args.workers > 1 else 'serial'} ({args.workers} worker{'s' if args.workers != 1 else ''})")
    print(f"Fail gate: {args.fail_on_severity}+ ({gated_failures} failures at or above threshold)")
    print(f"Wrote: {json_path}")
    print(f"Wrote: {md_path}")
    print(f"Wrote: {junit_path}")

    if gated_failures > 0:
        sys.exit(1)


if __name__ == "__main__":
    main()
