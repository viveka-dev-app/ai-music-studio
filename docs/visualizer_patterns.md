# Visualizer pattern library

Run `python -m audio_visualizer --list-patterns` for descriptions. Each pattern accepts the common `colors`, `intensity`, `opacity`, `seed`, `position`, `width_ratio`, and `height_ratio` settings. Patterns use the current normalized spectrum and scalar features. All animation uses absolute song time and a fixed seed, so rendering is repeatable.

Spectrum based geometry: `spectrum_bars`, `mirrored_bars`, `radial_spectrum`, `spectral_wave`, `fluid_ribbons`, `neon_wave`, `frequency_dots`, `spectrum_arc`, `spiral`, `frequency_rain`, `minimal_line`.

Event and energy geometry: `pulse_ring`, `ripple`, `heartbeat`, `geometric_pulse`, `audio_bloom`, `starburst`.

Atmospheric geometry: `orbit_particles`, `floating_particles`, `aurora`.

`heartbeat` is an artistic transient line. `spectral_wave` is explicitly a spectral representation. Neither claims to reproduce actual time-domain or physiological waveforms.
