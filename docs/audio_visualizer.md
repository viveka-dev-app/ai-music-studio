# Audio visualizer

`audio_visualizer` reads the existing `audio_analysis` feature dataset. It accepts JSON, gzip JSON and hybrid NPZ through the shared loader. Rendering samples the normalized feature arrays at `frame_index / render_fps`, interpolates between analysis frames, and uses the event timestamps for transient effects. It does not reanalyze audio. `spectral_wave` is an artistic spectral contour, not an actual waveform.

Install the `audio-visualizer` extra and place FFmpeg on PATH for video output. PNG frame output works without FFmpeg.

```sh
python -m audio_visualizer --list-patterns
python -m audio_visualizer --list-presets
python -m audio_visualizer --features features.json.gz --pattern radial_spectrum --output visualizer.mov --output-mode overlay --width 1920 --height 1080 --fps 30
python -m audio_visualizer --features features.json.gz --background background.mp4 --audio song.wav --subtitles lyrics.ass --output final.mp4
python -m audio_visualizer --features features.json.gz --showcase --output preview_frames
```

The overlay format is ProRes 4444 MOV. Composite output uses H.264 with AAC audio, preserving the input media visually but encoding the final audio. For a transparent debug sequence use `--output-mode frames`. The showcase creates per-pattern PNG sequences and a contact sheet. Export an inspectable director timeline with `--timeline-output timeline.json`.

```python
from audio_visualizer import VisualizerConfig, VisualizerEngine

config = VisualizerConfig.from_json("visualizer.json")
engine = VisualizerEngine(config)
engine.load_features("features.json.gz")
engine.render(background="background.mp4", audio="song.wav", output="final.mp4")
```

The flat versioned configuration maps directly to `VisualizerConfig`. It supports fixed, sequence, adaptive and hybrid modes; editable allowed patterns and colors; normalized layout; and an optional normalized subtitle exclusion rectangle `(x, y, width, height)`. When a layout intersects that rectangle, it is moved above it. The existing ASS renderer remains authoritative for actual subtitle placement.

Current runtime limitations: FFmpeg was not installed in the development environment, so alpha preservation and synchronized final video output require validation on a production host. The package uses Pillow for drawing because OpenCV is not installed here. The adaptive director uses feature energy rules and beat aligned 30 second segments; it does not identify song sections. Video output renders full RGBA frames and may be slow at 1080p. A true waveform requires source samples and is outside this feature-only renderer.

On the development machine, 30 frames of `minimal_line` at 320 × 180 rendered at 136.7 frames per second. This measures frame drawing only, excluding loading, FFmpeg and encoding. Python `tracemalloc` reported 0.04 MB peak after feature loading; it excludes NumPy and Pillow native allocations and is not a process memory benchmark. Other patterns and production resolutions have not been benchmarked.
