# osps-autofix-bot

Repository security baseline scanner + autofix generator inspired by OpenSSF Baseline controls.

## Why this project
Most repositories miss basic governance/security controls because setup is manual and inconsistent.

## Features
- Scan mode with strict/non-strict exit behavior.
- Autofix mode to scaffold missing controls.
- JSON output for CI pipelines.

## Controls checked
- `SECURITY.md`
- `.github/CODEOWNERS`
- `.github/dependabot.yml`
- `.github/pull_request_template.md`
- `.github/ISSUE_TEMPLATE/security-report.yml`
- `.github/workflows/release.yml`
- `.github/branch-protection.md`

## Run
```bash
cd open-source-projects/osps-autofix-bot
PYTHONPATH=src python -m osps_autofix_bot scan --repo ../..
PYTHONPATH=src python -m osps_autofix_bot autofix --repo /path/to/repo
```

CI gate example:
```bash
PYTHONPATH=src python -m osps_autofix_bot scan --repo . --strict
```
