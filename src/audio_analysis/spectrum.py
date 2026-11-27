from itertools import pairwise

import numpy as np


def weighted_bands(power: np.ndarray, frequencies: np.ndarray, edges: np.ndarray) -> np.ndarray:
    """Integrate piecewise-linear bin power over each band, dividing by band width."""
    result = np.empty((len(edges) - 1, power.shape[1]), dtype=np.float32)
    for index, (low, high) in enumerate(pairwise(edges)):
        interior = frequencies[(frequencies > low) & (frequencies < high)]
        points = np.r_[low, interior, high]
        left = np.searchsorted(frequencies, points, side="right") - 1
        left = np.clip(left, 0, len(frequencies) - 2)
        frac = ((points - frequencies[left]) / (frequencies[left + 1] - frequencies[left]))[:, None]
        sampled = power[left] * (1 - frac) + power[left + 1] * frac
        result[index] = np.sum((sampled[:-1] + sampled[1:]) * np.diff(points)[:, None] * 0.5, axis=0) / (high - low)
    return result
