# Audio analysis implementation plan

The existing project is a `src`-layout Python package. Its video module uses FFmpeg for final compositing, while audio validation probes files with FFmpeg. Neither currently performs DSP. The new package lives beside `ai_music_studio`, has no rendering imports, and is installed through the optional `audio-analysis` dependency group.

1. Decode with SoundFile where possible, falling back to librosa/audioread for compressed formats. Average channels to mono without gain normalization; resample to the configured analysis rate.
2. Compute one centered Hann STFT. Reuse its magnitude and power for RMS, bass, log bands, spectral flux, and optional full FFT. Keep internal hop and output FPS independent.
3. Compute librosa onset strength from the precomputed magnitude, then pass its envelope to onset and beat detection. Keep event timestamps on the native hop grid.
4. Normalize continuous measurements against whole-track maxima; convert spectrum and full FFT to dB relative to a whole-track reference. Interpolate features to a fixed output grid and preserve narrow peaks with interval maxima for transient channels.
5. Validate schema dimensions, ranges, timestamps and finite values before atomic JSON export. Use an atomic NPZ sidecar when requested.
6. Test synthetic audio and CLI behavior; run the existing test suite, then benchmark representative audio and document results.

The package will not change the existing video pipeline. A future renderer can load the JSON once and sample features by frame or timestamp.
