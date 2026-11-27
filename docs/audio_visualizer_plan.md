# Audio visualizer implementation plan

The repository uses a `src/` package layout. `audio_analysis.loader.load_features` validates JSON, gzip JSON and hybrid NPZ storage and returns an `AnalysisResult`. Its document has `metadata.feature_fps`, `duration_seconds`, `frame_count`, `spectrum_bands`; normalized scalar arrays and `spectrum`; and `events.beats`, `onsets`, `bpm`. The sample `audio_features.json` has 14,400 frames, 32 bands, 60 Hz and 240 seconds. The compressed `features.json.gz` is an alternative fixture. No audio analysis is needed for the visualizer.

The current video pipeline is `ai_music_studio.video`: `_filter_graph` builds scene scaling and zoom/pan, joins scenes, then applies ASS subtitles; `generate_video` adds the original audio and encodes H.264. `ass_layout.py` expresses safe margins but does not expose per-line bounding boxes. A conservative configurable exclusion area is therefore appropriate. The integration point is an optional transparent overlay input after scene joining and before ASS, leaving existing calls unchanged.

Implementation stages:

1. Define validated config, timeline interpolation and event windows, deterministic pattern registry, smoothing, RGBA drawing and a streaming writer. Start with bars, mirrored bars, radial spectrum, ribbons and minimal line.
2. Add 15 distinct pattern geometries, preview/showcase/contact sheet, palette presets and tests.
3. Build deterministic fixed, sequence, adaptive and hybrid timelines from rolling features, minimum segment duration and beat aligned boundaries. Crossfade in premultiplied alpha.
4. Stream overlay or direct composite into FFmpeg, integrate optionally with existing scene generation before ASS, document CLI and API, run tests and benchmark on available hardware.

The local virtual environment has NumPy and Pillow but no OpenCV, and FFmpeg is absent from PATH. Rendering uses Pillow/NumPy on CPU with an optional FFmpeg runtime dependency. FFmpeg video output and alpha preservation must be verified on a machine where FFmpeg is installed.
