from __future__ import annotations

import json
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path

from .exceptions import VideoGenerationError
from .media import existing_media, media_path

IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp"}
VIDEO_EXTENSIONS = {".mp4", ".mov", ".mkv", ".webm"}
AUDIO_EXTENSIONS = {".wav", ".mp3", ".flac", ".aac", ".opus"}


@dataclass(frozen=True)
class SceneAsset:
    path: Path
    duration: float
    is_video: bool
    camera_movement: str = ""


@dataclass(frozen=True)
class VideoOptions:
    width: int = 1920
    height: int = 1080
    fps: int = 30
    transition_seconds: float = 1.0

    def validate(self) -> None:
        if self.width < 2 or self.height < 2 or self.width % 2 or self.height % 2:
            raise ValueError("Video dimensions must be positive even numbers")
        if not 1 <= self.fps <= 120:
            raise ValueError("FPS must be between 1 and 120")
        if not 0 <= self.transition_seconds <= 5:
            raise ValueError("Transition duration must be between 0 and 5 seconds")


def _executable(name: str) -> str:
    path = shutil.which(name)
    if not path:
        raise VideoGenerationError(
            f"{name} was not found on PATH. Install FFmpeg and open a new terminal."
        )
    return path


def _audio_duration(audio: Path) -> float:
    command = [
        _executable("ffprobe"),
        "-v", "error",
        "-show_entries", "format=duration",
        "-of", "json",
        str(audio),
    ]
    try:
        result = subprocess.run(
            command, capture_output=True, text=True, timeout=60, check=True
        )
        duration = float(json.loads(result.stdout)["format"]["duration"])
    except (subprocess.SubprocessError, KeyError, ValueError, json.JSONDecodeError) as exc:
        raise VideoGenerationError(f"Could not determine audio duration: {exc}") from exc
    if duration <= 0:
        raise VideoGenerationError("Audio duration must be greater than zero")
    return duration


def _ass_filter_path(path: Path) -> str:
    # FFmpeg filter paths need escaping independent of shell quoting.
    return str(path.resolve()).replace("\\", "/").replace(":", r"\:").replace("'", r"\'")


def _filter_graph(
    count: int,
    segment: float,
    options: VideoOptions,
    *,
    durations: list[float] | None = None,
    video_inputs: list[bool] | None = None,
    camera_movements: list[str] | None = None,
    ass: Path | None = None,
    visualizer_input: int | None = None,
) -> str:
    fade = options.transition_seconds
    durations = durations or [segment] * count
    video_inputs = video_inputs or [False] * count
    camera_movements = camera_movements or [""] * count
    chains: list[str] = []
    for index in range(count):
        input_duration = durations[index] + fade
        base = (
            f"[{index}:v]scale={options.width}:{options.height}:"
            "force_original_aspect_ratio=increase,"
            f"crop={options.width}:{options.height},"
        )
        if video_inputs[index]:
            # Keep motion in supplied clips; loop/trim them to the scene length.
            chains.append(
                base + f"fps={options.fps},trim=duration={input_duration:.6f},"
                f"settb=AVTB,format=yuv420p,setpts=PTS-STARTPTS[v{index}]"
            )
        else:
            # Animate over the whole scene, including its outgoing dissolve.
            frames = max(2, round(input_duration * options.fps))
            progress = f"min(on/{frames - 1},1)"
            movement = camera_movements[index].lower()
            if any(word in movement for word in ("pan", "track", "lateral", "drift", "slide")):
                zoom = "1.14"
                direction = -1 if any(word in movement for word in ("left", "reverse")) else 1
                position = progress if direction == 1 else f"(1-{progress})"
                x = f"(iw-iw/zoom)*{position}"
                y = "(ih-ih/zoom)/2"
            else:
                pull = "pull" in movement or "out" in movement or (not movement and index % 2 == 1)
                zoom = f"1.14-0.14*{progress}" if pull else f"1+0.14*{progress}"
                x = "(iw-iw/zoom)/2"
                y = "(ih-ih/zoom)/2"
            chains.append(
                base + f"zoompan=z='{zoom}':x='{x}':y='{y}':d=1:"
                f"s={options.width}x{options.height}:"
                f"fps={options.fps},settb=AVTB,format=yuv420p,setpts=PTS-STARTPTS[v{index}]"
            )
    if count == 1:
        chains.append("[v0]null[vout]")
    elif fade == 0:
        joined = "".join(f"[v{i}]" for i in range(count))
        chains.append(f"{joined}concat=n={count}:v=1:a=0[vout]")
    else:
        previous = "v0"
        for index in range(1, count):
            output = "vout" if index == count - 1 else f"x{index}"
            offset = sum(durations[:index])
            chains.append(
                f"[{previous}][v{index}]xfade=transition=fade:"
                f"duration={fade:.6f}:offset={offset:.6f}[{output}]"
            )
            previous = output
    final = "vout"
    if visualizer_input is not None:
        chains.append(f"[vout][{visualizer_input}:v]overlay=shortest=1:format=auto[vvisual]")
        final = "vvisual"
    if ass:
        chains.append(f"[{final}]ass='{_ass_filter_path(ass)}'[vsub]")
    return ";".join(chains)


def _scene_assets(song_dir: Path, audio_duration: float) -> list[SceneAsset]:
    images_dir = media_path(song_dir / "images")
    if not images_dir.is_dir():
        images_dir = song_dir / "images"
    if not images_dir.is_dir():
        raise VideoGenerationError(f"Scene assets directory not found: {images_dir}")
    files = [p for p in images_dir.iterdir() if p.is_file()]
    clips_dir = images_dir / "videos"
    if clips_dir.is_dir():
        files.extend(p for p in clips_dir.iterdir() if p.is_file())
    assets: dict[str, Path] = {}
    for path in sorted(files):
        # A scene video takes precedence over its still image.
        if (path.suffix.lower() in IMAGE_EXTENSIONS | VIDEO_EXTENSIONS
                and (path.stem not in assets or path.suffix.lower() in VIDEO_EXTENSIONS)):
            assets[path.stem] = path
    if not assets:
        raise VideoGenerationError(f"No scene images or videos found in: {images_dir}")

    storyboard = song_dir / "storyboard.json"
    if not storyboard.is_file():
        segment = audio_duration / len(assets)
        return [SceneAsset(path, segment, path.suffix.lower() in VIDEO_EXTENSIONS)
                for _, path in sorted(assets.items())]

    try:
        scenes = json.loads(storyboard.read_text(encoding="utf-8-sig"))["scenes"]
        if not scenes:
            raise ValueError("storyboard has no scenes")
        result: list[SceneAsset] = []
        previous_end = 0.0
        for scene in scenes:
            number = int(scene["number"])
            start = float(scene["start_seconds"])
            end = float(scene["end_seconds"])
            if abs(start - previous_end) > 0.1 or end <= start:
                raise ValueError(f"scene {number} has a gap, overlap, or invalid duration")
            stem = f"scene-{number:02}"
            if stem not in assets:
                raise ValueError(f"scene {number} has no image or video in images/")
            path = assets[stem]
            result.append(SceneAsset(
                path, end - start, path.suffix.lower() in VIDEO_EXTENSIONS,
                str(scene.get("camera_movement", "")),
            ))
            previous_end = end
        if abs(previous_end - audio_duration) > 0.25:
            raise ValueError("storyboard duration does not match the selected audio")
        return result
    except (OSError, ValueError, KeyError, TypeError, json.JSONDecodeError) as exc:
        raise VideoGenerationError(f"Invalid storyboard {storyboard}: {exc}") from exc


def _ass_for_audio(song_dir: Path, audio: Path) -> Path | None:
    output_dir = song_dir / "output"
    exact = output_dir / f"{audio.stem}.ass"
    if exact.is_file():
        return exact
    files = sorted(output_dir.glob("*.ass"))
    return files[0] if len(files) == 1 else None


def _audio_files(song_dir: Path) -> list[Path]:
    approved = [existing_media(song_dir / f"approved{suffix}") for suffix in AUDIO_EXTENSIONS]
    approved = [path for path in approved if path.is_file()]
    if approved:
        return [min(approved, key=lambda p: p.suffix != ".wav")]
    audio_dirs = [song_dir / "output", media_path(song_dir / "output")]
    if not any(directory.is_dir() for directory in audio_dirs):
        return []
    files = sorted(path for directory in audio_dirs if directory.is_dir()
                   for path in directory.iterdir()
                   if path.is_file() and path.suffix.lower() in AUDIO_EXTENSIONS)
    # Prefer lossless WAV/FLAC when the same track has multiple encodings.
    by_stem: dict[str, Path] = {}
    priority = {".wav": 0, ".flac": 1, ".mp3": 2, ".aac": 3, ".opus": 4}
    for path in files:
        old = by_stem.get(path.stem)
        if old is None or priority[path.suffix.lower()] < priority[old.suffix.lower()]:
            by_stem[path.stem] = path
    return sorted(by_stem.values())


def generate_video(
    song_dir: Path,
    *,
    audio: Path | None = None,
    output: Path | None = None,
    overwrite: bool = False,
    options: VideoOptions | None = None,
    visualizer_overlay: Path | None = None,
) -> Path:
    options = options or VideoOptions()
    options.validate()
    song_dir = song_dir.resolve()
    if audio is None:
        available = _audio_files(song_dir)
        if not available:
            raise VideoGenerationError(f"Audio file not found in: {song_dir}")
        if len(available) != 1:
            raise VideoGenerationError(
                f"Expected one audio file for direct rendering in {song_dir}; found {len(available)}"
            )
        audio = available[0]
    audio = existing_media(audio.resolve())
    if output is not None:
        output = media_path(output)
    output = (output or media_path(song_dir / "output" / "video.mp4")).resolve()

    if not audio.is_file():
        raise VideoGenerationError(f"Audio file not found: {audio}")
    if output.exists() and not overwrite:
        raise VideoGenerationError(f"Output already exists: {output} (use --force to replace it)")

    duration = _audio_duration(audio)
    assets = _scene_assets(song_dir, duration)
    durations = [scene.duration for scene in assets]
    if options.transition_seconds >= min(durations):
        raise VideoGenerationError("Transition duration must be shorter than every scene")
    ass = _ass_for_audio(song_dir, audio)
    if visualizer_overlay is not None:
        visualizer_overlay = visualizer_overlay.resolve()
        if not visualizer_overlay.is_file():
            raise VideoGenerationError(f"Visualizer overlay not found: {visualizer_overlay}")

    ffmpeg = _executable("ffmpeg")
    temporary = output.with_name(f".{output.stem}.part{output.suffix}")
    output.parent.mkdir(parents=True, exist_ok=True)
    command = [ffmpeg, "-hide_banner", "-y"]
    for scene in assets:
        if scene.is_video:
            command.extend(["-stream_loop", "-1"])
        else:
            command.extend(["-loop", "1", "-framerate", str(options.fps)])
        command.extend(["-t", f"{scene.duration + options.transition_seconds:.6f}",
                        "-i", str(scene.path)])
    if visualizer_overlay is not None:
        command.extend(["-i", str(visualizer_overlay)])
    graph = _filter_graph(
        len(assets), duration / len(assets), options,
        durations=durations,
        video_inputs=[scene.is_video for scene in assets],
        camera_movements=[scene.camera_movement for scene in assets],
        ass=ass,
        visualizer_input=len(assets) if visualizer_overlay is not None else None,
    )
    command.extend([
        "-i", str(audio),
        "-filter_complex", graph,
        "-map", "[vsub]" if ass else "[vvisual]" if visualizer_overlay else "[vout]",
        "-map", f"{len(assets) + (1 if visualizer_overlay else 0)}:a:0",
        "-t", f"{duration:.6f}",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "320k",
        "-movflags", "+faststart", str(temporary),
    ])
    try:
        subprocess.run(command, check=True)
        temporary.replace(output)
    except subprocess.CalledProcessError as exc:
        temporary.unlink(missing_ok=True)
        raise VideoGenerationError(f"FFmpeg failed with exit code {exc.returncode}") from exc
    except OSError:
        temporary.unlink(missing_ok=True)
        raise
    return output


def generate_variation_videos(
    song_dir: Path,
    *,
    overwrite: bool = False,
    options: VideoOptions | None = None,
) -> list[Path]:
    """Render each audio master, using scene clips, storyboard and ASS when present."""
    song_dir = song_dir.resolve()
    audio_dir = media_path(song_dir / "output")
    audio_files = _audio_files(song_dir)
    if not audio_files:
        raise VideoGenerationError(f"No audio files found in: {audio_dir}")

    outputs: list[Path] = []
    for audio in audio_files:
        if audio.stem.startswith("song"):
            output = audio_dir / f"video{audio.stem.removeprefix('song')}.mp4"
        elif len(audio_files) == 1:
            output = audio_dir / "video.mp4"
        else:
            output = audio_dir / f"video_{audio.stem}.mp4"
        if output.exists() and not overwrite:
            outputs.append(output)
            continue
        outputs.append(
            generate_video(
                song_dir,
                audio=audio,
                output=output,
                overwrite=overwrite,
                options=options,
            )
        )
    return outputs
