"""Helpers for project-scoped filesystem paths."""

from pathlib import Path


def validate_project_id(project_id: str) -> str:
    """Reject identifiers that could escape a configured storage directory."""
    if not project_id or Path(project_id).name != project_id or project_id in {".", ".."}:
        raise ValueError("invalid_project_id")
    return project_id


def project_directory(root: Path, project_id: str) -> Path:
    return root / validate_project_id(project_id)


def project_file(root: Path, project_id: str, suffix: str) -> Path:
    return root / f"{validate_project_id(project_id)}{suffix}"
