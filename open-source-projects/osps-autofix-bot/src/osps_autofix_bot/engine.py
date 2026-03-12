from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from .templates import required_paths, resolve, template_map


@dataclass(frozen=True)
class ControlStatus:
    path: str
    present: bool
    description: str


@dataclass(frozen=True)
class ScanReport:
    repository: str
    controls: list[ControlStatus]

    @property
    def missing(self) -> list[ControlStatus]:
        return [control for control in self.controls if not control.present]

    @property
    def passed(self) -> list[ControlStatus]:
        return [control for control in self.controls if control.present]


def scan_repository(repo_root: str | Path) -> ScanReport:
    root = Path(repo_root).resolve()
    templates = template_map()

    controls: list[ControlStatus] = []
    for rel_path in required_paths():
        full_path = resolve(root, rel_path)
        controls.append(
            ControlStatus(
                path=rel_path,
                present=full_path.exists(),
                description=templates[rel_path].description,
            )
        )

    return ScanReport(repository=str(root), controls=controls)


def apply_autofixes(repo_root: str | Path, only_missing: bool = True) -> list[str]:
    root = Path(repo_root).resolve()
    report = scan_repository(root)
    templates = template_map()
    created: list[str] = []

    controls = report.missing if only_missing else report.controls
    for control in controls:
        template = templates[control.path]
        path = root.joinpath(template.path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(template.content, encoding="utf-8")
        created.append(template.path)

    return created
