"""Versioned visualizer settings and editable presets."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

PRESETS = {
    "cinematic": ("minimal_line", "fluid_ribbons", "radial_spectrum"),
    "romantic": ("audio_bloom", "fluid_ribbons", "pulse_ring"),
    "emotional": ("minimal_line", "aurora", "ripple"),
    "motivational": ("geometric_pulse", "starburst", "mirrored_bars"),
    "energetic": ("mirrored_bars", "frequency_rain", "starburst"),
    "acoustic": ("minimal_line", "frequency_dots", "fluid_ribbons"),
    "dreamy": ("aurora", "floating_particles", "spiral"),
    "minimal": ("minimal_line", "pulse_ring"),
    "electronic": ("spectrum_bars", "radial_spectrum", "frequency_rain"),
    "ambient": ("aurora", "orbit_particles", "ripple"),
    "dark_cinematic": ("spectrum_arc", "heartbeat", "audio_bloom"),
    "instagram_reels": ("pulse_ring", "mirrored_bars", "starburst"),
}


@dataclass
class VisualizerConfig:
    schema_version: str = "1.0.0"
    mode: str = "hybrid"
    preset: str = "cinematic"
    pattern: str = "minimal_line"
    allowed_patterns: list[str] = field(default_factory=list)
    width: int = 1920
    height: int = 1080
    fps: int = 30
    seed: int = 42
    opacity: float = 0.75
    intensity: float = 0.65
    sensitivity: float = 1.0
    position: str = "bottom_center"
    width_ratio: float = 0.65
    height_ratio: float = 0.18
    margin_ratio: float = 0.05
    subtitle_exclusion: tuple[float, float, float, float] | None = (0.1, 0.78, 0.8, 0.2)
    colors: list[str] = field(default_factory=lambda: ["#FFFFFF", "#FFD89B", "#C4A0FF"])
    transition_seconds: float = 1.5
    minimum_pattern_seconds: float = 15.0
    segments: list[dict] = field(default_factory=list)

    @classmethod
    def from_json(cls, path: str | Path) -> "VisualizerConfig":
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        config = cls(**data)
        config.validate()
        return config

    def validate(self) -> None:
        from .patterns import PATTERNS
        if self.schema_version != "1.0.0" or self.mode not in {"fixed", "sequence", "adaptive", "hybrid"}:
            raise ValueError("Unsupported visualizer schema or mode")
        if self.preset not in PRESETS or self.pattern not in PATTERNS:
            raise ValueError("Unknown preset or pattern")
        if any(p not in PATTERNS for p in self.allowed_patterns):
            raise ValueError("Unknown allowed pattern")
        if min(self.width, self.height) < 2 or self.width % 2 or self.height % 2 or not 1 <= self.fps <= 120:
            raise ValueError("Invalid render dimensions or FPS")
        if any(not 0 <= x <= 1 for x in (self.opacity, self.intensity, self.margin_ratio)) or self.sensitivity <= 0:
            raise ValueError("Invalid opacity, intensity, margin or sensitivity")
        if not 0 < self.width_ratio <= 1 or not 0 < self.height_ratio <= 1:
            raise ValueError("Invalid layout ratio")
        if self.position not in {"bottom_center", "top_center", "center", "bottom_left", "bottom_right", "left_edge", "right_edge"}:
            raise ValueError("Unknown position")
        if self.transition_seconds < 0 or self.minimum_pattern_seconds <= 0:
            raise ValueError("Invalid transition timing")
        for color in self.colors:
            if len(color) != 7 or not color.startswith("#"):
                raise ValueError("Colors must be #RRGGBB")
            int(color[1:], 16)
        if self.subtitle_exclusion is not None and (len(self.subtitle_exclusion) != 4 or any(not 0 <= x <= 1 for x in self.subtitle_exclusion)):
            raise ValueError("Invalid subtitle exclusion")
