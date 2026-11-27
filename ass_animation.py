"""Reusable, restrained ASS/libass animation override generation."""

from __future__ import annotations

from ass_layout import LayoutPosition
from theme_loader import ANIMATIONS, Theme


def animation_tags(
    preset: str,
    position: LayoutPosition,
    theme: Theme,
    duration_ms: int,
) -> str:
    if preset not in ANIMATIONS:
        raise ValueError(f"unknown animation {preset!r}")
    duration = max(0, duration_ms)
    fade_in = min(theme.fade_in_ms, duration // 2)
    fade_out = min(theme.fade_out_ms, duration - fade_in)
    animate_ms = min(theme.max_animation_ms, max(0, duration - fade_out))
    fade = f"\\fad({fade_in},{fade_out})" if preset != "none" or theme.exit_animation == "fade" else ""
    alignment = f"\\an{position.alignment}"
    blur = f"\\blur{theme.glow:g}" if theme.glow > 0 else ""
    rotation = f"\\frz{theme.rotation:g}" if theme.rotation else ""
    x, y = position.x, position.y

    if preset in ("fade", "none"):
        placement = f"\\pos({x},{y})"
        motion = ""
    elif preset == "soft_zoom":
        placement = f"\\pos({x},{y})"
        motion = (
            f"\\fscx{theme.scale_start:g}\\fscy{theme.scale_start:g}"
            f"\\t(0,{animate_ms},\\fscx{theme.scale_end:g}\\fscy{theme.scale_end:g})"
        )
    elif preset == "gentle_rise":
        distance = round(theme.movement or 28)
        placement = f"\\move({x},{y + distance},{x},{y},0,{animate_ms})"
        motion = ""
    elif preset == "slide_left":
        distance = round(theme.movement or 55)
        placement = f"\\move({x - distance},{y},{x},{y},0,{animate_ms})"
        motion = ""
    elif preset == "slide_right":
        distance = round(theme.movement or 55)
        placement = f"\\move({x + distance},{y},{x},{y},0,{animate_ms})"
        motion = ""
    else:  # dramatic_reveal
        placement = f"\\pos({x},{y})"
        start = min(theme.scale_start, 94)
        motion = (
            f"\\fscx{start:g}\\fscy{start:g}"
            f"\\t(0,{animate_ms},\\fscx{theme.scale_end:g}\\fscy{theme.scale_end:g}\\frz0)"
        )
    return "{" + alignment + placement + fade + blur + rotation + motion + "}"
