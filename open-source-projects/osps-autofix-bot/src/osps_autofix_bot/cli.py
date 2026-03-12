from __future__ import annotations

import argparse
import json
import sys

from .engine import apply_autofixes, scan_repository


def parser() -> argparse.ArgumentParser:
    cli = argparse.ArgumentParser(description="Scan and autofix repository security baseline controls.")
    subparsers = cli.add_subparsers(dest="command", required=True)

    scan = subparsers.add_parser("scan", help="Scan repository and report missing controls")
    scan.add_argument("--repo", default=".", help="Target repository path")
    scan.add_argument("--json", action="store_true", help="Emit JSON report")
    scan.add_argument("--strict", action="store_true", help="Exit 1 when controls are missing")

    autofix = subparsers.add_parser("autofix", help="Create missing controls from templates")
    autofix.add_argument("--repo", default=".", help="Target repository path")
    autofix.add_argument("--all", action="store_true", help="Rewrite all templates, not just missing")

    return cli


def run_scan(repo: str, as_json: bool, strict: bool) -> int:
    report = scan_repository(repo)

    if as_json:
        payload = {
            "repository": report.repository,
            "controls": [
                {
                    "path": control.path,
                    "present": control.present,
                    "description": control.description,
                }
                for control in report.controls
            ],
            "missing_count": len(report.missing),
            "pass_count": len(report.passed),
        }
        print(json.dumps(payload, indent=2))
    else:
        print(f"Repository: {report.repository}")
        print("status | control")
        print("-" * 60)
        for control in report.controls:
            status = "PASS" if control.present else "MISS"
            print(f"{status:<5} | {control.path:<42} | {control.description}")

        print("\nSummary")
        print(f"- Passed:  {len(report.passed)}")
        print(f"- Missing: {len(report.missing)}")

    if strict and report.missing:
        return 1
    return 0


def run_autofix(repo: str, rewrite_all: bool) -> int:
    created = apply_autofixes(repo_root=repo, only_missing=not rewrite_all)
    if created:
        print("Created/updated controls:")
        for path in created:
            print(f"- {path}")
    else:
        print("No changes needed. All controls already present.")
    return 0


def main() -> None:
    args = parser().parse_args()
    if args.command == "scan":
        exit_code = run_scan(repo=args.repo, as_json=args.json, strict=args.strict)
    else:
        exit_code = run_autofix(repo=args.repo, rewrite_all=args.all)
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
