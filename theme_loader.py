"""Load and validate cinematic typography theme definitions."""

from __future__ import annotations

import json
from dataclasses import dataclass, fields
from pathlib import Path
from typing import Any

THEME_DIR = Path(__file__).with_name("themes")
THEME_NAMES = ("minimal", "cinematic", "poetic", "hero", "kinetic")
ANIMATIONS = (
    "fade", "soft_zoom", "gentle_rise", "slide_left", "slide_right",
    "dramatic_reveal", "none",
)
LAYOUTS = (
    "bottom_center", "lower_middle", "center", "lower_left", "lower_right",
    "title_center", "title_asymmetric",
)


@dataclass(frozen=True)
class Theme:
    name: str
    primary_font: str = "Noto Sans"
    telugu_font: str = "Noto Sans Telugu"
    english_font: str = "Noto Sans"
    font_size: int = 54
    font_weight: int = 400
    primary_color: str = "#FFFFFF"
    accent_color: str = "#FFF0C8"
    outline_width: float = 2.5
    outline_color: str = "#000000"
    shadow_depth: float = 1.0
    shadow_color: str = "#80000000"
    glow: float = 0.0
    horizontal_alignment: str = "center"
    vertical_alignment: str = "bottom"
    margin_h: int = 100
    margin_v: int = 110
    safe_margin_x: int = 120
    safe_margin_y: int = 90
    max_visual_lines: int = 2
    max_characters: int = 52
    fade_in_ms: int = 150
    fade_out_ms: int = 150
    entrance_animation: str = "fade"
    exit_animation: str = "fade"
    scale_start: float = 100.0
    scale_end: float = 100.0
    rotation: float = 0.0
    movement: float = 0.0
    max_animation_ms: int = 700
    layout: str = "bottom_center"


@dataclass(frozen=True)
class Section:
    start_ms: int
    end_ms: int
    theme: str
    animation: str | None = None
    layout: str | None = None


@dataclass(frozen=True)
class SectionConfig:
    default_theme: str | None
    sections: tuple[Section, ...]


def _validate_theme(theme: Theme) -> Theme:
    if theme.name not in THEME_NAMES and not theme.name.strip():
        raise ValueError("theme name cannot be empty")
    if theme.entrance_animation not in ANIMATIONS:
        raise ValueError(f"invalid entrance_animation: {theme.entrance_animation}")
    if theme.exit_animation not in ("fade", "none"):
        raise ValueError("ASS theme exit_animation must be 'fade' or 'none'")
    if theme.layout not in LAYOUTS:
        raise ValueError(f"invalid layout: {theme.layout}")
    if theme.font_size <= 0 or theme.max_visual_lines not in (1, 2):
        raise ValueError("font_size must be positive and max_visual_lines must be 1 or 2")
    if min(theme.margin_h, theme.margin_v, theme.safe_margin_x, theme.safe_margin_y) < 0:
        raise ValueError("theme margins cannot be negative")
    if not 70 <= theme.scale_start <= 140 or not 70 <= theme.scale_end <= 140:
        raise ValueError("theme scale values must be between 70 and 140")
    if abs(theme.rotation) > 12:
        raise ValueError("theme rotation must be between -12 and 12 degrees")
    return theme


def theme_from_dict(data: dict[str, Any], *, source: str = "theme") -> Theme:
    allowed = {item.name for item in fields(Theme)}
    unknown = sorted(set(data) - allowed)
    if unknown:
        raise ValueError(f"{source}: unknown theme properties: {', '.join(unknown)}")
    try:
        return _validate_theme(Theme(**data))
    except TypeError as exc:
        raise ValueError(f"{source}: invalid theme data: {exc}") from exc


def load_theme(name: str = "minimal", config_path: Path | None = None) -> Theme:
    if config_path:
        path = config_path
    else:
        if name not in THEME_NAMES:
            raise ValueError(f"unknown theme {name!r}; choose from {', '.join(THEME_NAMES)}")
        path = THEME_DIR / f"{name}.json"
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"invalid theme JSON in {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise TypeError(f"theme config must contain a JSON object: {path}")
    data.setdefault("name", name)
    return theme_from_dict(data, source=str(path))


def load_sections(path: Path | None) -> SectionConfig:
    if path is None:
        return SectionConfig(None, ())
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"invalid sections JSON in {path}: {exc}") from exc
    if not isinstance(data, dict) or not isinstance(data.get("sections", []), list):
        raise TypeError("sections config must be an object containing a sections array")
    default = data.get("default_theme")
    if default is not None and default not in THEME_NAMES:
        raise ValueError(f"unknown default theme {default!r}")
    sections: list[Section] = []
    for index, item in enumerate(data.get("sections", [])):
        if not isinstance(item, dict):
            raise TypeError(f"section {index} must be an object")
        try:
            start = round(float(item["start"]) * 1000)
            end = round(float(item["end"]) * 1000)
            theme = str(item["theme"])
        except (KeyError, TypeError, ValueError) as exc:
            raise ValueError(f"section {index} requires numeric start/end and a theme") from exc
        if start < 0 or end <= start or theme not in THEME_NAMES:
            raise ValueError(f"section {index} has an invalid range or theme")
        animation, layout = item.get("animation"), item.get("layout")
        if animation is not None and animation not in ANIMATIONS:
            raise ValueError(f"section {index} has invalid animation {animation!r}")
        if layout is not None and layout not in LAYOUTS:
            raise ValueError(f"section {index} has invalid layout {layout!r}")
        sections.append(Section(start, end, theme, animation, layout))
    sections.sort(key=lambda section: (section.start_ms, section.end_ms))
    return SectionConfig(default, tuple(sections))
