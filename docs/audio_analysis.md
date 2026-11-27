# Audio analysis

Install with `python -m pip install -e ".[audio-analysis]"`. This optional CPU-only package does not modify the existing music or video pipeline. Run `python -m audio_analysis input.wav -o features.json` or `python -m audio_analysis --help`. Python usage:

```python
from audio_analysis import AnalysisConfig, AudioAnalyzer

result = AudioAnalyzer(AnalysisConfig(feature_fps=60)).analyze("song.wav")
result.save_json("features.json")
frame = result.at_frame(30)
sample = result.at_time(0.5)
```

`result.save("features.json", storage_format="compact")` writes four decimal places for normalized features by default. Other choices are `json` (legacy schema and six decimal places), `gzip` (use a `.json.gz` path), and `hybrid` (a JSON manifest plus a `.features.npz` file). Use `precision=5` to override JSON feature rounding or `dtype="float16"` for hybrid normalized features; hybrid defaults to float32. BPM, events, normalization references, frequency metadata, and duration retain their native precision. Analysis values are not rounded until export. Load any format with `from audio_analysis import load_features; result = load_features("features.json")`. The returned result supports `at_frame()` and `at_time()`.

```bash
python -m audio_analysis song.wav -o features.json --storage-format compact
python -m audio_analysis song.wav -o features.json.gz --storage-format gzip
python -m audio_analysis song.wav -o features.json --storage-format hybrid --dtype float32
python -m audio_analysis song.wav -o features.json --storage-format hybrid --dtype float16 --full-spectrum
```

Hybrid NPZ contains named `rms`, `bass_energy`, `spectrum`, `onset_strength`, `spectral_flux`, and `beat_pulse` arrays. Optional `full_spectrum_db` remains float32. The JSON manifest retains schema version, metadata, events, and a relative NPZ filename. Move the JSON and NPZ together.

The loader accepts formats supported by SoundFile or librosa's decoder backend, typically WAV, FLAC, OGG, MP3 and, where supported, M4A. Channels are averaged arithmetically to mono without gain normalization. Opposite-phase stereo content can cancel. Original sample rate, channel count, and duration are retained. Analysis resamples to 44.1 kHz by default; the original file is untouched.

One centered Hann STFT uses a 4096 sample window and 512 sample hop by default. Frame `k` is centered at `k * hop_length / sample_rate`; padding at the boundaries is handled by librosa. Spectral power is squared magnitude. RMS comes from window-corrected spectral power. Bass energy is the square root of average spectral power from 20 to 250 Hz. Spectrum bands have logarithmic edges; piecewise-linear interpolation at FFT bin positions followed by trapezoidal integration and division by band width avoids empty narrow bands. The spectrum is converted to `10 log10(power / track_max_band_power)`, floored at -80 dB, then mapped to [0, 1].

Spectral flux is the mean positive difference between consecutive magnitude spectra; its first frame is zero. Onset strength uses `librosa.onset.onset_strength` with the existing power spectrogram converted to dB. Its native-hop envelope is reused by `librosa.onset.onset_detect` and `librosa.beat.beat_track`. Beat and onset events remain native-hop timestamps. BPM is JSON `null` if fewer than two beats are detected. The beat pulse is a separate spectral-flux signal: `pulse[k] = max(flux[k], pulse[k-1] * exp(-1/(fps*tau)))`, where `tau` defaults to 0.15 seconds. Flux transients are not necessarily musical beats.

RMS, bass energy, onset strength, and flux use whole-track maximum references recorded in metadata. Silence yields zero. No per-frame normalization is applied. These normalized values are visualization features, while references record raw measurements. The first output frame is at zero. There are `ceil(duration * fps)` output frames at `index/fps`. Linear interpolation clamps at the input timeline boundaries. Onset strength and flux also retain native peaks by assigning them to the first output frame at or after their timestamp. All continuous features have the same frame count. Values are rounded only during JSON export.

The schema version is `1.0.0`. `features` is column oriented, with scalar channels of length `frame_count` and `spectrum` shaped `[frame_count, spectrum_bands]`. `events` stores BPM and sorted beat/onset seconds. `metadata` contains analysis settings, band edges and centers, normalization references, and feature definitions. JSON is strictly finite and validated before writing. `--full-spectrum` exports magnitude in dB relative to the maximum STFT magnitude, with a finite floor. Its default `npz` format writes `features.spectrum.npz` containing `spectrum_db` shaped `[frame_count, fft_size/2+1]`; `--full-spectrum-format json` embeds the same matrix. It is a magnitude representation and cannot reconstruct the source signal.

`--overwrite` is required to replace outputs. JSON and NPZ are individually written to temporary files and atomically replaced. For an NPZ pair, a process interruption between replacements can leave the new NPZ alongside the old JSON; callers should treat JSON as the commit marker.

The default data supports spectrum bars, radial displays, bass pulses, particles, and energy-driven motion without rerunning analysis. Exact waveforms and stereo vectorscopes need separate time-domain or stereo data. Visual attack, release, glow, and compositing belong to a renderer. The existing FFmpeg pipeline can load this JSON beside each song and sample by frame index or timestamp.

## Benchmarks

Measured on the local Windows CPU using `generated-song-1.mp3` (60 seconds, 960,621 bytes), Python 3.14 and warm librosa caches:

| Mode | Analysis time | JSON size | NPZ size | Python allocation peak |
|---|---:|---:|---:|---:|
| Default, 60 FPS, 32 bands | 14.48 s | 2,473,079 bytes | — | 342.4 MiB |
| Full FFT NPZ | 10.83 s | 2,498,515 bytes | 17,258,340 bytes | 342.5 MiB |

The full FFT run was faster because it followed the first run and benefited from warmed caches. The memory figure is `tracemalloc` Python allocations, not process RSS; native library memory may be higher. Run `python scripts/benchmark_audio_analysis.py song.mp3` for local measurements. Full FFT export increases storage substantially; leave it disabled for routine batch processing.

### Storage format comparison

Measured on the same 240 second `albums/tholi-vaanalo/nee-navve-na-lokam/output/song.wav` (46,080,078 bytes). The previously generated JSON was 10,162,241 bytes. Each row uses one in-memory analysis result, with the same frames, events, and metadata. Sizes include the NPZ sidecar where applicable. Times are wall clock; memory is peak Python allocation tracked separately for save and load, excluding native library allocations. Maximum error compares loaded normalized feature values against the unrounded in-memory result. The full machine-readable record is [audio_storage_benchmark.json](audio_storage_benchmark.json).

| Format | Total size | Reduction vs original | Save | Load | Save peak | Load peak | Maximum error |
|---|---:|---:|---:|---:|---:|---:|---:|
| Standard JSON, 6 places | 4,754,103 B | 2.14× | 2.46 s | 0.91 s | 20.2 MiB | 21.9 MiB | 5.0e-7 |
| Compact JSON, 4 places | 3,707,712 B | 2.74× | 2.45 s | 0.83 s | 20.2 MiB | 20.9 MiB | 5.0e-5 |
| GZIP JSON, 6 places | 1,800,494 B | 5.64× | 3.02 s | 0.79 s | 20.2 MiB | 22.1 MiB | 5.0e-7 |
| Hybrid NPZ float32 | 1,897,499 B | 5.35× | 0.25 s | 1.08 s | 11.1 MiB | 19.1 MiB | 0 |
| Hybrid NPZ float16 | 886,317 B | 11.47× | 0.21 s | 1.12 s | 4.4 MiB | 18.2 MiB | 2.44e-4 |

The analysis itself took 14.92 seconds and reached 1,125 MiB of tracked Python allocation on this run. Storage optimization does not change that analysis cost. For the local pipeline, use **GZIP JSON as the preferred new output format**: it is one file, loads fastest among the compressed choices, is smaller than float32 hybrid, and introduces only six-place JSON rounding. Keep standard JSON as the default CLI behavior for existing consumers and choose GZIP explicitly with `--storage-format gzip`. Use hybrid float32 when save throughput or exact feature values matter most; choose float16 only after checking the renderer's visual tolerance.
