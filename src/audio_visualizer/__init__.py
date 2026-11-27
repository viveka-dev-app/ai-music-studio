"""Deterministic, CPU-based audio visualizations from precomputed features."""

from .config import VisualizerConfig
from .engine import VisualizerEngine
from .patterns import PATTERNS

__all__ = ["VisualizerConfig", "VisualizerEngine", "PATTERNS"]
