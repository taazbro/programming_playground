# otel-governor

OpenTelemetry governance engine for controlling telemetry quality, privacy risk, and spend.

## Why this project
Teams adopt OTel quickly, then suffer from high-cardinality explosions, PII leakage, and observability over-spend.

## Features
- Enforce per-attribute cardinality limits.
- Redact sensitive values with configurable regex patterns.
- Deterministic sampling by record name/trace id.
- Produce governance report with cost estimate.

## Run
```bash
cd open-source-projects/otel-governor
PYTHONPATH=src python -m otel_governor \
  --input data/sample_telemetry.jsonl \
  --policy config/policy.json \
  --output governed_telemetry.jsonl \
  --report governance_report.json
```

## Output
- `governed_telemetry.jsonl`: transformed telemetry stream
- `governance_report.json`: summary counters and estimated cost
