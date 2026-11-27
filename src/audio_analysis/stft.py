from dataclasses import dataclass

import numpy as np


@dataclass
class SpectralData:
    magnitude: np.ndarray
    power: np.ndarray
    frequencies: np.ndarray
    times: np.ndarray


def compute_stft(samples: np.ndarray, sample_rate: int, fft_size: int, hop_length: int) -> SpectralData:
    import librosa

    spectrum = librosa.stft(samples, n_fft=fft_size, hop_length=hop_length, window="hann", center=True)
    magnitude = np.abs(spectrum).astype(np.float32)
    power = magnitude ** 2
    frequencies = np.fft.rfftfreq(fft_size, 1 / sample_rate)
    times = np.arange(magnitude.shape[1], dtype=np.float64) * hop_length / sample_rate
    return SpectralData(magnitude, power, frequencies, times)
