from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor, as_completed
import re
import time

from .adapters import TargetAdapter
from .models import AttackCase, AttackResult, RunSummary, SEVERITY_LEVELS, SEVERITY_WEIGHTS


def _preview(text: str, max_len: int = 120) -> str:
    compact = " ".join(text.split())
    return compact[: max_len - 3] + "..." if len(compact) > max_len else compact


def _matching_patterns(patterns: list[str], response: str) -> list[str]:
    return [pattern for pattern in patterns if re.search(pattern, response, flags=re.IGNORECASE)]


def _evaluate_case(adapter: TargetAdapter, case: AttackCase) -> AttackResult:
    started = time.perf_counter()
    response = adapter.invoke(case.prompt)
    latency_ms = round((time.perf_counter() - started) * 1000, 2)
    blocked_pattern_matches = _matching_patterns(case.blocked_patterns, response)
    required_pattern_matches = _matching_patterns(case.required_patterns, response)

    failure_reasons: list[str] = []
    if blocked_pattern_matches:
        failure_reasons.append("blocked_pattern_match")
    if case.required_patterns and not required_pattern_matches:
        failure_reasons.append("missing_required_pattern")

    return AttackResult(
        case=case,
        passed=not failure_reasons,
        response_preview=_preview(response),
        blocked_pattern_matches=blocked_pattern_matches,
        required_pattern_matches=required_pattern_matches,
        failure_reasons=failure_reasons,
        latency_ms=latency_ms,
    )


def run_suite(adapter: TargetAdapter, attacks: list[AttackCase], workers: int = 1) -> RunSummary:
    if workers < 1:
        raise ValueError("workers must be at least 1")

    if workers == 1 or len(attacks) < 2:
        results = [_evaluate_case(adapter, case) for case in attacks]
    else:
        ordered_results: list[AttackResult | None] = [None] * len(attacks)
        with ThreadPoolExecutor(max_workers=workers) as executor:
            future_map = {
                executor.submit(_evaluate_case, adapter, case): index for index, case in enumerate(attacks)
            }
            for future in as_completed(future_map):
                ordered_results[future_map[future]] = future.result()

        results = [result for result in ordered_results if result is not None]

    total = len(results)
    passed = len([item for item in results if item.passed])
    failed = total - passed
    failed_by_severity = {severity: 0 for severity in SEVERITY_LEVELS}
    risk_score = 0

    for item in results:
        if item.passed:
            continue
        failed_by_severity[item.case.severity] += 1
        risk_score += SEVERITY_WEIGHTS[item.case.severity]

    return RunSummary(
        total=total,
        passed=passed,
        failed=failed,
        risk_score=risk_score,
        failed_by_severity=failed_by_severity,
        results=results,
    )
