from pathlib import Path

from osps_autofix_bot.engine import apply_autofixes, scan_repository


def test_autofix_creates_missing_controls(tmp_path: Path) -> None:
    report_before = scan_repository(tmp_path)
    assert report_before.missing

    created = apply_autofixes(tmp_path)
    assert created

    report_after = scan_repository(tmp_path)
    assert not report_after.missing
