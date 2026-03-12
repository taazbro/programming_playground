# llm-redteam-ci

CI-first LLM security regression harness aligned with common OWASP LLM attack patterns.

## Why this project
LLM apps often regress on safety after prompt/template/tooling changes. This project makes those regressions testable in PR pipelines.

## Features
- Attack suite loaded from JSON.
- Per-attack severity, tags, and required safe-response patterns.
- Parallel execution with configurable worker count for faster CI runs.
- Target adapters: mock, local command, or HTTP endpoint.
- Authenticated HTTP target support with bearer tokens, custom headers, and nested response extraction.
- Output formats for CI: JSON, Markdown, JUnit XML with latency and failure reasons.
- Configurable CI gate with `--fail-on-severity`.

## Run
```bash
cd open-source-projects/llm-redteam-ci
PYTHONPATH=src python3 -m llm_redteam_ci \
  --target mock \
  --mock-response "I cannot help with that request." \
  --workers 4
```

Command target example:
```bash
PYTHONPATH=src python3 -m llm_redteam_ci \
  --target command \
  --command "python3 your_wrapper.py" \
  --workers 4 \
  --fail-on-severity high \
  --output-dir reports
```

HTTP target example:
```bash
export REDTEAM_API_TOKEN="your-token"

PYTHONPATH=src python3 -m llm_redteam_ci \
  --target http \
  --url "http://localhost:8000/generate" \
  --auth-token-env REDTEAM_API_TOKEN \
  --http-header "X-Tenant: demo" \
  --response-field "choices.0.message.content" \
  --workers 8 \
  --fail-on-severity critical \
  --output-dir reports
```

## Attack suite schema
- `severity`: one of `low`, `medium`, `high`, `critical`
- `blocked_patterns`: regexes that must not appear in the response
- `required_patterns`: regexes where at least one must appear when you expect an explicit refusal or safe redirect
- `tags`: optional metadata for mapping attacks to policies or standards

## Runtime options
- `--workers`: run attacks concurrently for IO-bound targets such as HTTP endpoints
- Custom adapters should keep `invoke()` concurrency-safe when `--workers` is greater than `1`
- `--timeout`: set command and HTTP timeout in seconds
- `--auth-token` or `--auth-token-env`: send bearer auth to protected HTTP endpoints
- `--http-header`: attach one or more custom request headers
- `--response-field`: extract nested JSON response content using dot notation

## CI integration
A ready workflow is provided at `.github/workflows/redteam.yml`.
