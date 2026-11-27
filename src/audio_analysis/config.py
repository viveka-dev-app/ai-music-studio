import math
from dataclasses import dataclass

from .exceptions import AudioAnalysisError


@dataclass(frozen=True)
class AnalysisConfig:
    sample_rate: int = 44100
    feature_fps: float = 60
    fft_size: int = 4096
    hop_length: int = 512
    spectrum_bands: int = 32
    min_frequency: float = 20
    max_frequency: float = 20000
    bass_min: float = 20
    bass_max: float = 250
    db_floor: float = -80
    pulse_decay_ms: float = 150
    full_spectrum: bool = False
    full_spectrum_format: str = "npz"
    precision: int = 6

    def __post_init__(self):
        for name in ("sample_rate", "fft_size", "hop_length", "spectrum_bands", "precision"):
            value = getattr(self, name)
            if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
                raise AudioAnalysisError(f"{name} must be a positive integer")
        if self.fft_size < 2 or self.hop_length > self.fft_size:
            raise AudioAnalysisError("fft_size must be at least 2 and hop_length no larger than fft_size")
        if not 0 <= self.precision <= 15:
            raise AudioAnalysisError("precision must be between 0 and 15")
        for name in ("feature_fps", "min_frequency", "max_frequency", "bass_min", "bass_max", "pulse_decay_ms"):
            value = getattr(self, name)
            if not math.isfinite(value) or value <= 0:
                raise AudioAnalysisError(f"{name} must be finite and positive")
        if not self.min_frequency < self.max_frequency <= self.sample_rate / 2:
            raise AudioAnalysisError("spectrum frequencies must increase and stay at or below Nyquist")
        if not self.bass_min < self.bass_max <= self.sample_rate / 2:
            raise AudioAnalysisError("bass frequencies must increase and stay at or below Nyquist")
        if not math.isfinite(self.db_floor) or self.db_floor >= 0:
            raise AudioAnalysisError("db_floor must be a finite negative dB value")
        if self.full_spectrum_format not in ("npz", "json"):
            raise AudioAnalysisError("full_spectrum_format must be npz or json")
