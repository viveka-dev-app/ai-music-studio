import gzip
import json
import subprocess
import sys

import numpy as np
import pytest
import soundfile as sf

from audio_analysis import AnalysisConfig, AudioAnalyzer, load_features
from audio_analysis.exceptions import AudioAnalysisError
from audio_analysis.schema import FEATURE_NAMES, validate


@pytest.fixture(scope="module")
def analyzed(tmp_path_factory):
    directory = tmp_path_factory.mktemp("storage_audio")
    rate = 44100
    seconds = np.arange(rate) / rate
    signal = (0.2 * np.sin(2 * np.pi * 110 * seconds) +
              0.1 * np.sin(2 * np.pi * 880 * seconds)).astype(np.float32)
    path = directory / "source.wav"
    sf.write(path, signal, rate, subtype="FLOAT")
    return AudioAnalyzer(AnalysisConfig(full_spectrum=True)).analyze(path)


@pytest.mark.parametrize("storage_format,dtype,tolerance", [
    ("json", "float32", 0.0000006),
    ("compact", "float32", 0.000051),
    ("gzip", "float32", 0.0000006),
    ("hybrid", "float32", 0.0000001),
    ("hybrid", "float16", 0.00025),
])
def test_roundtrip(analyzed, tmp_path, storage_format, dtype, tolerance):
    suffix = ".json.gz" if storage_format == "gzip" else ".json"
    path = tmp_path / f"features{suffix}"
    original = analyzed.document
    analyzed.save(path, storage_format=storage_format, dtype=dtype)
    loaded = load_features(path)
    validate(loaded.document)
    assert loaded.document["schema_version"] == original["schema_version"]
    assert loaded.document["events"] == original["events"]
    assert loaded.document["metadata"]["normalization"] == original["metadata"]["normalization"]
    assert loaded.document["metadata"]["frame_count"] == 60
    for name in FEATURE_NAMES:
        expected = np.asarray(original["features"][name])
        actual = np.asarray(loaded.document["features"][name])
        assert actual.shape == expected.shape
        assert np.max(np.abs(actual - expected)) <= tolerance
    assert loaded.full_spectrum_db.shape == (60, 2049)
    assert loaded.at_frame(0)["spectrum"] == loaded.document["features"]["spectrum"][0]
    assert np.isfinite(loaded.at_time(0.5)["rms"])
    if storage_format == "hybrid":
        with np.load(tmp_path / "features.features.npz", allow_pickle=False) as archive:
            assert set(archive.files) == set(FEATURE_NAMES) | {"full_spectrum_db"}
            assert all(archive[name].dtype == np.dtype(dtype) for name in FEATURE_NAMES)
            assert archive["full_spectrum_db"].dtype == np.float32
    elif storage_format == "gzip":
        with gzip.open(path, "rt", encoding="utf-8") as handle:
            assert json.load(handle)["schema_version"] == "1.0.0"


def test_analysis_not_rounded(analyzed, tmp_path):
    before = analyzed.document["features"]["spectrum"][0][0]
    analyzed.save(tmp_path / "compact.json", storage_format="compact")
    after = analyzed.document["features"]["spectrum"][0][0]
    assert before == after
    compact = json.loads((tmp_path / "compact.json").read_text())
    assert compact["events"] == analyzed.document["events"]
    assert compact["metadata"]["band_edges_hz"] == analyzed.document["metadata"]["band_edges_hz"]
    assert all(value == round(value, 4) for row in compact["features"]["spectrum"] for value in row)


def test_loader_rejects_missing_or_wrong_sidecar(analyzed, tmp_path):
    path = tmp_path / "hybrid.json"
    analyzed.save(path, storage_format="hybrid")
    sidecar = tmp_path / "hybrid.features.npz"
    sidecar.unlink()
    with pytest.raises(AudioAnalysisError, match="Could not load"):
        load_features(path)


def test_cli_storage_arguments(tmp_path):
    source = tmp_path / "source.wav"
    sf.write(source, np.zeros(4410, dtype=np.float32), 44100)
    output = tmp_path / "features.json"
    command = [sys.executable, "-m", "audio_analysis", str(source), "-o", str(output),
               "--storage-format", "hybrid", "--dtype", "float16", "--precision", "4"]
    assert subprocess.run(command, capture_output=True, check=False).returncode == 0
    assert load_features(output).document["metadata"]["frame_count"] == 6
    invalid = command[:-1] + ["30"]
    assert subprocess.run(invalid, capture_output=True, check=False).returncode == 2
    gzip_path = tmp_path / "features.json.gz"
    compressed = [sys.executable, "-m", "audio_analysis", str(source), "-o", str(gzip_path),
                  "--storage-format", "gzip"]
    assert subprocess.run(compressed, capture_output=True, check=False).returncode == 0
    assert load_features(gzip_path).document["metadata"]["frame_count"] == 6
