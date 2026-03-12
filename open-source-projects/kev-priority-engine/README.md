# kev-priority-engine

Risk-based vulnerability prioritization engine that combines:
- CISA KEV (known exploited vulnerabilities)
- FIRST EPSS exploit probability
- asset business criticality and exposure
- reachability and aging signal

## Why this project
Security teams often patch by raw CVSS, which under-prioritizes actively exploited flaws and critical business systems.

## Features
- Live feed ingestion from KEV + EPSS.
- Offline deterministic fallback mode.
- Explainable score rationale for each finding.
- Ticket payload generation for Jira/GitHub automation.

## Run
```bash
cd open-source-projects/kev-priority-engine
PYTHONPATH=src python -m kev_priority_engine --offline --top 5
```

With live feeds:
```bash
PYTHONPATH=src python -m kev_priority_engine --top 10 --output prioritized.json
```

## Input format
- `data/sample_assets.json`
- `data/sample_findings.json`

## Output
- Ranked table to stdout.
- Optional JSON output with embedded ticket payloads.
