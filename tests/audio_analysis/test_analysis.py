import json
import math
import subprocess
import sys

import numpy as np
import pytest
import soundfile as sf

from audio_analysis import AnalysisConfig, AudioAnalyzer
from audio_analysis.exceptions import AudioAnalysisError
from audio_analysis.schema import validate
from audio_analysis.spectral_flux import beat_pulse, spectral_flux
from audio_analysis.spectrum import weighted_bands


def write_wav(path, signal, rate=44100):
    sf.write(path, signal, rate, subtype="FLOAT")
    return path


def test_config():
    with pytest.raises(AudioAnalysisError, match="Nyquist"):
        AnalysisConfig(sample_rate=22050)
    with pytest.raises(AudioAnalysisError, match="hop_length"):
        AnalysisConfig(hop_length=8192)


@pytest.mark.parametrize("rate", [22050, 44100, 48000])
def test_sine_and_timeline(tmp_path, rate):
    time = np.arange(rate) / rate
    signal = 0.3 * np.sin(2 * np.pi * 110 * time)
    result = AudioAnalyzer().analyze(write_wav(tmp_path / "tone.wav", signal, rate))
    doc = result.document
    validate(doc)
    assert doc["metadata"]["frame_count"] == 60
    assert doc["metadata"]["original_sample_rate"] == rate
    assert len(doc["features"]["rms"]) == 60
    assert max(doc["features"]["bass_energy"]) > 0.9
    assert all(0 <= x <= 1 for x in doc["features"]["rms"])
    assert len(result.at_frame(0)["spectrum"]) == 32
    assert result.at_time(0.5)["rms"] > 0


def test_silence_and_short_clip(tmp_path):
    result = AudioAnalyzer().analyze(write_wav(tmp_path / "silent.wav", np.zeros(1000)))
    assert all(x == 0 for x in result.document["features"]["rms"])
    assert all(x == 0 for x in result.document["features"]["spectral_flux"])
    assert result.document["events"]["bpm"] is None


def test_stereo_and_empty(tmp_path):
    signal = np.column_stack((np.ones(4096) * 0.25, np.ones(4096) * -0.25))
    result = AudioAnalyzer().analyze(write_wav(tmp_path / "stereo.wav", signal))
    assert result.document["metadata"]["original_channels"] == 2
    assert max(result.document["features"]["rms"]) == 0
    with pytest.raises(AudioAnalysisError):
        AudioAnalyzer().analyze(write_wav(tmp_path / "empty.wav", np.array([])))
    corrupt = tmp_path / "corrupt.wav"
    corrupt.write_bytes(b"not audio")
    with pytest.raises(AudioAnalysisError, match="decode"):
        AudioAnalyzer().analyze(corrupt)


def test_amplitude_transition_and_frequency_allocation(tmp_path):
    rate = 44100
    time = np.arange(rate * 2) / rate
    signal = np.sin(2 * np.pi * 80 * time) * np.where(time < 1, 0.05, 0.5)
    result = AudioAnalyzer().analyze(write_wav(tmp_path / "transition.wav", signal))
    features = result.document["features"]
    assert np.mean(features["rms"][80:110]) > 5 * np.mean(features["rms"][10:40])
    assert max(features["spectral_flux"][55:65]) > max(features["spectral_flux"][10:40])
    assert np.mean(features["spectrum"][80][3:9]) > np.mean(features["spectrum"][80][20:28])


def test_spectrum_boundary():
    frequencies = np.array([0., 100., 200.])
    power = np.array([[0.], [1.], [0.]])
    result = weighted_bands(power, frequencies, np.array([50., 75., 125.]))
    assert result[0, 0] > 0
    assert result[1, 0] > result[0, 0]


def test_transient_and_pulse():
    magnitude = np.array([[0, 0, 1, 1, 0], [0, 0, 0, 0, 0]], dtype=float)
    flux = spectral_flux(magnitude)
    assert flux[0] == flux[1] == 0
    assert flux[2] > 0
    pulse = beat_pulse(np.array([0, 1, 0, 0], dtype=float), 10, 150)
    assert pulse[1] == 1
    assert pulse[2] == pytest.approx(math.exp(-100 / 150))


def test_export_and_determinism(tmp_path):
    path = write_wav(tmp_path / "tone.wav", np.sin(2 * np.pi * 440 * np.arange(22050) / 44100))
    analyzer = AudioAnalyzer(AnalysisConfig(full_spectrum=True, feature_fps=24))
    first = analyzer.analyze(path)
    second = analyzer.analyze(path)
    assert first.document == second.document
    target = tmp_path / "features.json"
    first.save_json(target)
    assert json.loads(target.read_text())["schema_version"] == "1.0.0"
    sidecar = np.load(tmp_path / "features.spectrum.npz")["spectrum_db"]
    assert sidecar.shape == (12, 2049)
    assert np.isfinite(sidecar).all()
    with pytest.raises(AudioAnalysisError):
        first.save_json(target)
    embedded = AudioAnalyzer(AnalysisConfig(full_spectrum=True, full_spectrum_format="json")).analyze(path)
    embedded.save_json(tmp_path / "embedded.json")
    assert len(json.loads((tmp_path / "embedded.json").read_text())["features"]["full_spectrum_db"][0]) == 2049


def test_cli(tmp_path):
    source = write_wav(tmp_path / "input.wav", np.zeros(4410))
    output = tmp_path / "out.json"
    command = [sys.executable, "-m", "audio_analysis", str(source), "-o", str(output)]
    assert subprocess.run(command, capture_output=True, check=False).returncode == 0
    assert output.exists()
    assert subprocess.run(command, capture_output=True, check=False).returncode == 2
    assert subprocess.run(command + ["--overwrite", "--fps", "25"], capture_output=True, check=False).returncode == 0
