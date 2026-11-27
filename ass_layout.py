"""Deterministic, safe-area-aware ASS layout presets."""

from __future__ import annotations

from dataclasses import dataclass

from theme_loader import LAYOUTS, Theme


@dataclass(frozen=True)
class LayoutPosition:
    x: int
    y: int
    alignment: int


def layout_position(
    name: str,
    theme: Theme,
    width: int,
    height: int,
    *,
    event_index: int = 0,
) -> LayoutPosition:
    if name not in LAYOUTS:
        raise ValueError(f"unknown layout {name!r}")
    sx, sy = width / 1920, height / 1080
    left = max(round(theme.safe_margin_x * sx), round(theme.margin_h * sx))
    right = width - left
    top = max(round(theme.safe_margin_y * sy), 1)
    bottom = height - max(round(theme.safe_margin_y * sy), round(theme.margin_v * sy))
    center_x = width // 2
    positions = {
        "bottom_center": LayoutPosition(center_x, bottom, 2),
        "lower_middle": LayoutPosition(center_x, round(height * 0.72), 5),
        "center": LayoutPosition(center_x, height // 2, 5),
        "lower_left": LayoutPosition(left, round(height * 0.72), 4),
        "lower_right": LayoutPosition(right, round(height * 0.72), 6),
        "title_center": LayoutPosition(center_x, height // 2, 5),
    }
    if name == "title_asymmetric":
        # A stable two-position cadence, used only when explicitly selected.
        return LayoutPosition(
            left if event_index % 2 == 0 else right,
            max(top, round(height * (0.42 if event_index % 2 == 0 else 0.58))),
            4 if event_index % 2 == 0 else 6,
        )
    return positions[name]
