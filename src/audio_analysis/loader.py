"""Unified reader for standard, compact, GZIP, and hybrid datasets."""

import gzip
import json
from pathlib import Path

import numpy as np

from .analyzer import AnalysisResult
from .exceptions import AudioAnalysisError
from .schema import FEATURE_NAMES, validate


def load_features(path: str | Path) -> AnalysisResult:
    path = Path(path)
    try:
        with path.open("rb") as handle:
            compressed = handle.read(2) == b"\x1f\x8b"
        opener = gzip.open if compressed else open
        with opener(path, "rt", encoding="utf-8") as handle:
            document = json.load(handle)
        validate(document)
        metadata = document["metadata"]
        storage = metadata.get("storage", {})
        full_spectrum = None
        if storage.get("format") == "hybrid":
            filename = storage["feature_file"]
            if Path(filename).name != filename:
                raise AudioAnalysisError("Hybrid feature_file must be a local filename")
            with np.load(path.parent / filename, allow_pickle=False) as archive:
                expected = set(FEATURE_NAMES)
                if metadata["full_spectrum_included"]:
                    expected.add("full_spectrum_db")
                if set(archive.files) != expected:
                    raise AudioAnalysisError("Hybrid NPZ feature names do not match metadata")
                features = {}
                for name in FEATURE_NAMES:
                    values = archive[name]
                    shape = ((metadata["frame_count"], metadata["spectrum_bands"])
                             if name == "spectrum" else (metadata["frame_count"],))
                    if values.shape != shape or values.dtype != np.dtype(storage["dtype"]):
                        raise AudioAnalysisError(f"Invalid {name} array shape or dtype")
                    features[name] = values.tolist()
                if "full_spectrum_db" in expected:
                    full_spectrum = archive["full_spectrum_db"]
                    if (full_spectrum.shape != (metadata["frame_count"], metadata["fft_size"] // 2 + 1)
                            or full_spectrum.dtype != np.float32 or not np.isfinite(full_spectrum).all()):
                        raise AudioAnalysisError("Invalid full spectrum array shape")
            document["features"] = features
        elif metadata.get("full_spectrum_included"):
            if "full_spectrum_db" in document["features"]:
                full_spectrum = np.asarray(document["features"]["full_spectrum_db"], dtype=np.float32)
            elif metadata.get("full_spectrum_sidecar"):
                filename = metadata["full_spectrum_sidecar"]
                if Path(filename).name != filename:
                    raise AudioAnalysisError("Full spectrum sidecar must be a local filename")
                with np.load(path.parent / filename, allow_pickle=False) as archive:
                    full_spectrum = archive["spectrum_db"]
        validate(document)
        return AnalysisResult(document, full_spectrum)
    except (OSError, ValueError, KeyError, TypeError, json.JSONDecodeError) as exc:
        raise AudioAnalysisError(f"Could not load feature dataset {path}: {exc}") from exc
