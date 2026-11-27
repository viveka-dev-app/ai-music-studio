"""Atomic serialization for the versioned feature dataset."""

import gzip
import json
import os
import tempfile
from pathlib import Path

import numpy as np

from .exceptions import AudioAnalysisError
from .schema import FEATURE_NAMES, validate

STORAGE_FORMATS = ("json", "compact", "gzip", "hybrid")
STORAGE_DTYPES = ("float32", "float16")


def _rounded_features(features: dict, precision: int) -> dict:
    return {name: np.round(np.asarray(values, dtype=np.float64), precision).tolist()
            if name in FEATURE_NAMES else values
            for name, values in features.items()}


def _temporary_path(parent: Path, suffix: str) -> Path:
    with tempfile.NamedTemporaryFile(dir=parent, suffix=suffix, delete=False) as handle:
        return Path(handle.name)


def save(document: dict, path: str | Path, *, storage_format: str = "json", precision: int = 6,
         dtype: str = "float32", overwrite: bool = False, pretty: bool = False,
         full_spectrum: np.ndarray | None = None) -> None:
    """Serialize features; never modify the in-memory analysis result."""
    if storage_format not in STORAGE_FORMATS:
        raise AudioAnalysisError(f"storage_format must be one of {', '.join(STORAGE_FORMATS)}")
    if dtype not in STORAGE_DTYPES:
        raise AudioAnalysisError("dtype must be float32 or float16")
    if not isinstance(precision, int) or not 0 <= precision <= 15:
        raise AudioAnalysisError("precision must be an integer between 0 and 15")
    validate(document)
    if full_spectrum is not None:
        metadata = document["metadata"]
        expected_shape = (metadata["frame_count"], metadata["fft_size"] // 2 + 1)
        if full_spectrum.shape != expected_shape or not np.isfinite(full_spectrum).all():
            raise AudioAnalysisError("Full spectrum must have the configured frame/bin shape and finite values")
    path = Path(path)
    if storage_format == "gzip" and path.suffix != ".gz":
        raise AudioAnalysisError("GZIP output path must end in .gz")
    manifest = {**document, "metadata": dict(document["metadata"])}
    manifest["metadata"].pop("storage", None)
    if storage_format != "hybrid":
        manifest["features"] = _rounded_features(document["features"], precision)
    sidecar = None
    arrays = None
    if storage_format == "hybrid":
        sidecar = path.with_suffix(".features.npz")
        arrays = {name: np.asarray(document["features"][name], dtype=dtype) for name in FEATURE_NAMES}
        if full_spectrum is not None:
            arrays["full_spectrum_db"] = np.asarray(full_spectrum, dtype=np.float32)
        manifest["features"] = {}
        manifest["metadata"]["storage"] = {"format": "hybrid", "feature_file": sidecar.name,
            "dtype": dtype, "arrays": list(arrays)}
        manifest["metadata"].pop("full_spectrum_sidecar", None)
        if full_spectrum is not None:
            manifest["metadata"]["full_spectrum_format"] = "npz"
    elif full_spectrum is not None and document["metadata"].get("full_spectrum_format") == "npz":
        sidecar = path.with_suffix(".spectrum.npz")
        arrays = {"spectrum_db": np.asarray(full_spectrum, dtype=np.float32)}
        manifest["metadata"]["full_spectrum_sidecar"] = sidecar.name
    validate(manifest)
    targets = [path] + ([sidecar] if sidecar else [])
    if not overwrite and any(target.exists() for target in targets):
        existing = next(target for target in targets if target.exists())
        raise AudioAnalysisError(f"Output exists; pass overwrite=True: {existing}")
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = []
    try:
        if sidecar is not None:
            npz_temp = _temporary_path(path.parent, ".npz")
            temporary.append(npz_temp)
            with npz_temp.open("wb") as handle:
                np.savez_compressed(handle, **arrays)
                handle.flush()
                os.fsync(handle.fileno())
        main_temp = _temporary_path(path.parent, ".json.gz" if storage_format == "gzip" else ".json")
        temporary.append(main_temp)
        opener = gzip.open if storage_format == "gzip" else open
        with opener(main_temp, "wt", encoding="utf-8") as handle:
            json.dump(manifest, handle, allow_nan=False, indent=2 if pretty else None,
                      separators=None if pretty else (",", ":"))
        if sidecar is not None:
            os.replace(npz_temp, sidecar)
        os.replace(main_temp, path)
    finally:
        for temporary_path in temporary:
            temporary_path.unlink(missing_ok=True)
