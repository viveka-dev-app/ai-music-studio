from dataclasses import dataclass
from pathlib import Path

import numpy as np

from .exceptions import AudioAnalysisError


@dataclass
class LoadedAudio:
    samples: np.ndarray
    original_sample_rate: int
    original_channels: int
    duration_seconds: float


def load_audio(path: str | Path, sample_rate: int) -> LoadedAudio:
    import librosa
    import soundfile as sf

    path = Path(path)
    if not path.is_file():
        raise AudioAnalysisError(f"Audio file not found: {path}")
    try:
        data, original_rate = sf.read(path, dtype="float32", always_2d=True)
    except (OSError, RuntimeError, ValueError):
        try:
            data, original_rate = librosa.load(path, sr=None, mono=False)
            data = np.asarray(data, dtype=np.float32)
            data = data.T if data.ndim == 2 else data[:, None]
        except Exception as exc:
            raise AudioAnalysisError(f"Could not decode audio file {path}: {exc}") from exc
    if data.shape[0] == 0:
        raise AudioAnalysisError(f"Audio file is empty: {path}")
    channels = data.shape[1]
    duration = data.shape[0] / original_rate
    samples = np.mean(data, axis=1, dtype=np.float32)
    if not np.all(np.isfinite(samples)):
        raise AudioAnalysisError("Audio samples contain NaN or Infinity")
    if original_rate != sample_rate:
        samples = librosa.resample(samples, orig_sr=original_rate, target_sr=sample_rate)
    return LoadedAudio(samples.astype(np.float32, copy=False), original_rate, channels, duration)
