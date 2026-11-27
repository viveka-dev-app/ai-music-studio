"""Timestamp sampling and once-only event windows."""

from __future__ import annotations

from bisect import bisect_left, bisect_right

import numpy as np


class FeatureTimeline:
    def __init__(self, result):
        doc = result.document
        self.duration = float(doc["metadata"]["duration_seconds"])
        self.fps = float(doc["metadata"]["feature_fps"])
        self.features = {k: np.asarray(v, dtype=np.float32) for k, v in doc["features"].items() if k != "full_spectrum_db"}
        self.count = len(self.features["rms"])
        self.beats = doc["events"]["beats"]
        self.onsets = doc["events"]["onsets"]
        self.bpm = doc["events"]["bpm"]

    def at(self, seconds: float) -> dict:
        pos = min(max(seconds * self.fps, 0), self.count - 1)
        lo = int(pos)
        hi = min(lo + 1, self.count - 1)
        blend = pos - lo
        return {k: v[lo] * (1 - blend) + v[hi] * blend for k, v in self.features.items()}

    def events_between(self, start: float, end: float) -> dict:
        return {
            "beats": self.beats[bisect_left(self.beats, start):bisect_left(self.beats, end)],
            "onsets": self.onsets[bisect_left(self.onsets, start):bisect_left(self.onsets, end)],
        }

    def nearest_beat(self, seconds: float, tolerance: float = 0.4) -> float:
        index = bisect_left(self.beats, seconds)
        choices = self.beats[max(0, index - 1):index + 1]
        return min(choices, key=lambda t: abs(t - seconds)) if choices and min(abs(t - seconds) for t in choices) <= tolerance else seconds
