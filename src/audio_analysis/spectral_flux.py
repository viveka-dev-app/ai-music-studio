import numpy as np


def spectral_flux(magnitude: np.ndarray) -> np.ndarray:
    """Mean positive magnitude change across consecutive frames."""
    delta = np.diff(magnitude, axis=1, prepend=magnitude[:, :1])
    return np.mean(np.maximum(delta, 0), axis=0).astype(np.float32)


def beat_pulse(flux: np.ndarray, fps: float, decay_ms: float) -> np.ndarray:
    decay = np.exp(-1000 / (fps * decay_ms))
    pulse = np.empty_like(flux)
    previous = 0.0
    for index, value in enumerate(flux):
        previous = max(float(value), previous * decay)
        pulse[index] = previous
    return pulse
