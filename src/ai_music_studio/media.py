"""Locate large assets in the ignored media mirror of the project tree."""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
MEDIA_ROOT = PROJECT_ROOT / "media"


def media_path(path: Path) -> Path:
    """Map a project path to media/, leaving paths outside this checkout alone."""
    path = path.resolve()
    try:
        relative = path.relative_to(PROJECT_ROOT)
    except ValueError:
        return path
    if relative.parts and relative.parts[0] == "media":
        return path
    return MEDIA_ROOT / relative


def existing_media(path: Path) -> Path:
    """Prefer an existing local asset, then its location in media/."""
    return path if path.exists() else media_path(path)
