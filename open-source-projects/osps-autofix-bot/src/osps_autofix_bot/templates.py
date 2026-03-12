from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Template:
    path: str
    content: str
    description: str


TEMPLATES: list[Template] = [
    Template(
        path="SECURITY.md",
        description="Security policy and reporting process",
        content="""# Security Policy

## Supported Versions
Document which branches/versions receive security updates.

## Reporting a Vulnerability
Email: security@example.com

Please include:
- affected component
- proof of concept or reproduction steps
- impact assessment

We will acknowledge reports within 3 business days.
""",
    ),
    Template(
        path=".github/CODEOWNERS",
        description="Explicit ownership for critical paths",
        content="""# Default owners
* @your-org/maintainers

# Security-sensitive areas
/.github/ @your-org/security
/scripts/ @your-org/platform
""",
    ),
    Template(
        path=".github/dependabot.yml",
        description="Automated dependency update policy",
        content="""version: 2
updates:
  - package-ecosystem: "pip"
    directory: "/"
    schedule:
      interval: "weekly"
    open-pull-requests-limit: 10
  - package-ecosystem: "github-actions"
    directory: "/"
    schedule:
      interval: "weekly"
""",
    ),
    Template(
        path=".github/pull_request_template.md",
        description="PR quality and security checklist",
        content="""## Summary

## Change Type
- [ ] Feature
- [ ] Bug fix
- [ ] Security improvement
- [ ] Documentation

## Security Checklist
- [ ] No secrets in code/config
- [ ] Dependencies reviewed or pinned
- [ ] Input validation added/updated where needed
- [ ] Logging does not expose sensitive data

## Testing
- [ ] Unit tests
- [ ] Manual verification
""",
    ),
    Template(
        path=".github/ISSUE_TEMPLATE/security-report.yml",
        description="Structured private security issue intake",
        content="""name: Security report
about: Report a potential security issue
labels: [security]
body:
  - type: textarea
    id: summary
    attributes:
      label: Summary
      description: What is the issue?
    validations:
      required: true
  - type: textarea
    id: impact
    attributes:
      label: Impact
      description: What could an attacker do?
  - type: textarea
    id: reproduction
    attributes:
      label: Reproduction
      description: Steps or proof of concept.
""",
    ),
    Template(
        path=".github/workflows/release.yml",
        description="Signed release workflow scaffold",
        content="""name: release
on:
  workflow_dispatch:

jobs:
  release:
    runs-on: ubuntu-latest
    permissions:
      contents: write
      id-token: write
    steps:
      - uses: actions/checkout@v4
      - name: Build artifacts
        run: echo "build here"
      - name: Install cosign
        uses: sigstore/cosign-installer@v3
      - name: Sign artifacts
        run: |
          echo "sign artifacts with cosign here"
""",
    ),
    Template(
        path=".github/branch-protection.md",
        description="Documented branch protection requirements",
        content="""# Branch Protection Baseline

Required settings for the default branch:
- Require pull request before merging
- Require at least 1 approval
- Require status checks to pass
- Dismiss stale approvals on new commits
- Restrict force pushes and deletions
""",
    ),
]


def template_map() -> dict[str, Template]:
    return {template.path: template for template in TEMPLATES}


def required_paths() -> list[str]:
    return [template.path for template in TEMPLATES]


def resolve(repo_root: Path, relative_path: str) -> Path:
    return repo_root.joinpath(relative_path)
