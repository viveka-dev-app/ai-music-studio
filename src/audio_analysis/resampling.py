import math

import numpy as np


def output_times(duration: float, fps: float) -> np.ndarray:
    return np.arange(math.ceil(duration * fps), dtype=np.float64) / fps


def resample(values: np.ndarray, source_times: np.ndarray, target_times: np.ndarray, *, peaks: bool = False) -> np.ndarray:
    values = np.asarray(values)
    if values.ndim == 2:
        return np.stack([resample(row, source_times, target_times, peaks=peaks) for row in values], axis=1)
    result = np.interp(target_times, source_times, values, left=values[0], right=values[-1]).astype(np.float32)
    if peaks and target_times.size:
        # Retain transients narrower than an output frame without moving their onset earlier.
        indices = np.ceil(source_times * (1 / (target_times[1] - target_times[0]) if target_times.size > 1 else 1)).astype(int)
        valid = (indices >= 0) & (indices < len(result))
        np.maximum.at(result, indices[valid], values[valid])
    return result
