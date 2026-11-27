import math

from .exceptions import AudioAnalysisError

SCHEMA_VERSION = "1.0.0"
SCALAR_FEATURES = ("rms", "bass_energy", "onset_strength", "spectral_flux", "beat_pulse")
FEATURE_NAMES = (*SCALAR_FEATURES, "spectrum")


def validate(document: dict) -> None:
    if document.get("schema_version") != SCHEMA_VERSION:
        raise AudioAnalysisError("Unsupported schema_version")
    metadata, features, events = (document[key] for key in ("metadata", "features", "events"))
    count = metadata["frame_count"]
    bands = metadata["spectrum_bands"]
    storage = metadata.get("storage")
    if storage is not None and storage.get("format") == "hybrid" and not features:
        if not isinstance(storage.get("feature_file"), str) or not set(FEATURE_NAMES) <= set(storage.get("arrays", [])):
            raise AudioAnalysisError("Invalid hybrid feature manifest")
    else:
        for name in SCALAR_FEATURES:
            values = features[name]
            if len(values) != count or any(not math.isfinite(x) or not 0 <= x <= 1 for x in values):
                raise AudioAnalysisError(f"Invalid {name} feature shape or values")
        spectrum = features["spectrum"]
        if len(spectrum) != count or any(len(row) != bands or any(not math.isfinite(x) or not 0 <= x <= 1 for x in row) for row in spectrum):
            raise AudioAnalysisError("Invalid spectrum shape or values")
    for name in ("beats", "onsets"):
        values = events[name]
        if values != sorted(values) or any(not math.isfinite(x) or not 0 <= x <= metadata["duration_seconds"] for x in values):
            raise AudioAnalysisError(f"Invalid {name} timestamps")
    if events["bpm"] is not None and (not math.isfinite(events["bpm"]) or events["bpm"] <= 0):
        raise AudioAnalysisError("Invalid BPM")
