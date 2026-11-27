import numpy as np


def normalize(values: np.ndarray) -> tuple[np.ndarray, float]:
    reference = float(np.max(values, initial=0))
    if reference <= 1e-12:
        return np.zeros_like(values, dtype=np.float32), reference
    return np.clip(values / reference, 0, 1).astype(np.float32), reference


def decibels(values: np.ndarray, reference: float, floor: float, *, power: bool = False) -> np.ndarray:
    if reference <= 1e-12:
        return np.full_like(values, floor, dtype=np.float32)
    factor = 10 if power else 20
    ratio = np.maximum(values / reference, 10 ** (floor / factor))
    return np.maximum(factor * np.log10(ratio), floor).astype(np.float32)
