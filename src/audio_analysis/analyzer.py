from dataclasses import dataclass
from pathlib import Path

import numpy as np

from .audio_loader import load_audio
from .config import AnalysisConfig
from .exporter import save
from .normalization import decibels, normalize
from .resampling import output_times, resample
from .schema import SCHEMA_VERSION, validate
from .spectral_flux import beat_pulse, spectral_flux
from .spectrum import weighted_bands
from .stft import compute_stft


@dataclass
class AnalysisResult:
    document: dict
    full_spectrum_db: np.ndarray | None = None
    precision: int = 6

    def save_json(self, path: str | Path, *, overwrite: bool = False, pretty: bool = False) -> None:
        self.save(path, storage_format="json", overwrite=overwrite, pretty=pretty)

    def save(self, path: str | Path, *, storage_format: str = "json", precision: int | None = None,
             dtype: str = "float32", overwrite: bool = False, pretty: bool = False) -> None:
        save(self.document, path, storage_format=storage_format,
             precision=(4 if storage_format == "compact" else self.precision) if precision is None else precision,
             dtype=dtype, overwrite=overwrite, pretty=pretty, full_spectrum=self.full_spectrum_db)

    def at_frame(self, index: int) -> dict:
        if not 0 <= index < self.document["metadata"]["frame_count"]:
            raise IndexError(index)
        return {name: values[index] for name, values in self.document["features"].items() if name != "full_spectrum_db"}

    def at_time(self, seconds: float) -> dict:
        fps = self.document["metadata"]["feature_fps"]
        count = self.document["metadata"]["frame_count"]
        if not 0 <= seconds <= self.document["metadata"]["duration_seconds"]:
            raise ValueError("Timestamp outside audio duration")
        position = min(seconds * fps, count - 1)
        low = int(position)
        high = min(low + 1, count - 1)
        blend = position - low
        features = self.document["features"]
        return {name: ((1 - blend) * np.asarray(values[low]) + blend * np.asarray(values[high])).tolist()
                for name, values in features.items() if name != "full_spectrum_db"}


class AudioAnalyzer:
    def __init__(self, config: AnalysisConfig | None = None):
        self.config = config or AnalysisConfig()

    def analyze(self, path: str | Path) -> AnalysisResult:
        import librosa

        config = self.config
        audio = load_audio(path, config.sample_rate)
        spectral = compute_stft(audio.samples, config.sample_rate, config.fft_size, config.hop_length)
        targets = output_times(audio.duration_seconds, config.feature_fps)
        weighted_power = spectral.power[0] + spectral.power[-1] + 2 * np.sum(spectral.power[1:-1], axis=0)
        rms_raw = np.sqrt(weighted_power / (config.fft_size * np.sum(np.hanning(config.fft_size) ** 2)))
        edges = np.geomspace(config.min_frequency, config.max_frequency, config.spectrum_bands + 1)
        band_power = weighted_bands(spectral.power, spectral.frequencies, edges)
        bass_power = weighted_bands(spectral.power, spectral.frequencies, np.array([config.bass_min, config.bass_max]))[0]
        bass_raw = np.sqrt(bass_power)
        onset = librosa.onset.onset_strength(S=librosa.power_to_db(spectral.power, ref=1.0), sr=config.sample_rate, hop_length=config.hop_length, center=False)
        onset = np.asarray(onset, dtype=np.float32)
        onset_times = np.arange(len(onset)) * config.hop_length / config.sample_rate
        onsets = librosa.onset.onset_detect(onset_envelope=onset, sr=config.sample_rate, hop_length=config.hop_length, units="time", backtrack=False)
        tempo, beats = librosa.beat.beat_track(onset_envelope=onset, sr=config.sample_rate, hop_length=config.hop_length, units="time")
        bpm = float(np.asarray(tempo).reshape(-1)[0])
        beats = np.asarray(beats, dtype=float)
        if len(beats) < 2 or not np.isfinite(bpm) or bpm <= 0:
            bpm = None
            beats = np.array([])
        flux_raw = spectral_flux(spectral.magnitude)
        raw = {"rms": rms_raw, "bass_energy": bass_raw, "onset_strength": onset, "spectral_flux": flux_raw}
        references = {}
        normalized = {}
        for name, values in raw.items():
            normalized[name], references[name] = normalize(values)
        band_reference = float(np.max(band_power, initial=0))
        references["spectrum_power"] = band_reference
        band_db = decibels(band_power, band_reference, config.db_floor, power=True)
        band_normalized = np.clip((band_db - config.db_floor) / -config.db_floor, 0, 1)
        features = {}
        for name, values in normalized.items():
            times = onset_times if name == "onset_strength" else spectral.times
            features[name] = resample(values, times, targets, peaks=name in ("onset_strength", "spectral_flux"))
        features["spectrum"] = resample(band_normalized, spectral.times, targets)
        features["beat_pulse"] = beat_pulse(features["spectral_flux"], config.feature_fps, config.pulse_decay_ms)
        full_db = None
        if config.full_spectrum:
            magnitude_reference = float(np.max(spectral.magnitude, initial=0))
            references["full_spectrum_magnitude"] = magnitude_reference
            full_db = resample(decibels(spectral.magnitude, magnitude_reference, config.db_floor), spectral.times, targets)
            if config.full_spectrum_format == "json":
                features["full_spectrum_db"] = full_db
        serialized = {name: values.tolist() for name, values in features.items()}
        metadata = {
            "source_file": Path(path).name, "duration_seconds": audio.duration_seconds,
            "original_sample_rate": audio.original_sample_rate, "analysis_sample_rate": config.sample_rate,
            "original_channels": audio.original_channels, "channel_strategy": "arithmetic_mean",
            "feature_fps": config.feature_fps, "frame_count": len(targets), "fft_size": config.fft_size,
            "hop_length": config.hop_length, "window": "hann", "stft_centered": True,
            "spectrum_bands": config.spectrum_bands, "frequency_scale": "logarithmic",
            "frequency_min_hz": config.min_frequency, "frequency_max_hz": config.max_frequency,
            "band_edges_hz": edges.tolist(), "band_centers_hz": np.sqrt(edges[:-1] * edges[1:]).tolist(),
            "bass_min_hz": config.bass_min, "bass_max_hz": config.bass_max,
            "normalization": {"method": "track_maximum", "db_floor": config.db_floor, "references": references},
            "beat_pulse_decay_ms": config.pulse_decay_ms, "full_spectrum_included": config.full_spectrum,
            "full_spectrum_format": config.full_spectrum_format if config.full_spectrum else None,
            "full_spectrum_frequency_bins_hz": spectral.frequencies.tolist() if config.full_spectrum else None,
            "feature_definitions": {"rms": "windowed RMS, relative amplitude", "bass_energy": "band mean power square root", "spectrum": "band mean power in relative dB", "onset_strength": "librosa spectral onset envelope", "spectral_flux": "mean positive magnitude change", "beat_pulse": "spectral flux peak with exponential release"},
        }
        events = {"bpm": bpm, "beats": [float(x) for x in beats if 0 <= x <= audio.duration_seconds],
                  "onsets": [float(x) for x in onsets if 0 <= x <= audio.duration_seconds]}
        document = {"schema_version": SCHEMA_VERSION, "metadata": metadata, "features": serialized, "events": events}
        validate(document)
        return AnalysisResult(document, full_db, config.precision)
