from pathlib import Path
from unittest.mock import Mock

import pytest

from ai_music_studio.exceptions import VideoGenerationError
from ai_music_studio.video import (
    VideoOptions,
    _filter_graph,
    _scene_assets,
    generate_variation_videos,
    generate_video,
)


def _song(tmp_path: Path) -> Path:
    song = tmp_path / "track"
    (song / "output").mkdir(parents=True)
    (song / "images").mkdir()
    (song / "output" / "song.wav").write_bytes(b"audio")
    (song / "images" / "01.png").write_bytes(b"image")
    (song / "images" / "02.png").write_bytes(b"image")
    return song


def test_filter_graph_crossfades_to_vout():
    graph = _filter_graph(3, 10.0, VideoOptions())
    assert "offset=10.000000[x1]" in graph
    assert "offset=20.000000[vout]" in graph
    assert "scale=1920:1080" in graph
    assert "zoompan=z='1+0.14*min(on/329,1)'" in graph
    assert "zoompan=z='1.14-0.14*min(on/329,1)'" in graph


def test_filter_graph_uses_storyboard_pan_for_entire_scene():
    graph = _filter_graph(
        2, 20.0, VideoOptions(fps=30),
        camera_movements=["slow lateral track", "pan left"],
    )
    assert "x='(iw-iw/zoom)*min(on/629,1)'" in graph
    assert "x='(iw-iw/zoom)*(1-min(on/629,1))'" in graph
    assert "xfade=transition=fade:duration=1.000000:offset=20.000000" in graph


def test_storyboard_accepts_utf8_bom(tmp_path):
    song = tmp_path / "track"
    images = song / "images"
    images.mkdir(parents=True)
    (images / "scene-01.png").write_bytes(b"image")
    (song / "storyboard.json").write_text(
        '{"scenes": [{"number": 1, "start_seconds": 0, "end_seconds": 10}]}',
        encoding="utf-8-sig",
    )

    assets = _scene_assets(song, 10.0)
    assert [(asset.path.name, asset.duration) for asset in assets] == [
        ("scene-01.png", 10.0)
    ]


def test_missing_audio_has_clear_error(tmp_path):
    with pytest.raises(VideoGenerationError, match="Audio file not found"):
        generate_video(tmp_path)


def test_generate_video_builds_ffmpeg_command_and_moves_atomically(tmp_path, monkeypatch):
    song = _song(tmp_path)
    output = song / "output" / "video.mp4"
    monkeypatch.setattr("ai_music_studio.video.shutil.which", lambda name: name)
    monkeypatch.setattr("ai_music_studio.video._audio_duration", lambda path: 20.0)

    def run(command, **kwargs):
        Path(command[-1]).write_bytes(b"mp4")
        return Mock(returncode=0)

    monkeypatch.setattr("ai_music_studio.video.subprocess.run", run)
    result = generate_video(song)
    assert result == output
    assert output.read_bytes() == b"mp4"


def test_existing_output_is_protected(tmp_path):
    song = _song(tmp_path)
    (song / "output" / "video.mp4").write_bytes(b"existing")
    with pytest.raises(VideoGenerationError, match="use --force"):
        generate_video(song)


def test_variations_get_matching_video_names_and_existing_is_skipped(tmp_path, monkeypatch):
    song = _song(tmp_path)
    (song / "output" / "song_01.wav").write_bytes(b"variation")
    primary = song / "output" / "video.mp4"
    primary.write_bytes(b"existing")
    generated: list[tuple[Path, Path]] = []

    def generate(song_dir, *, audio, output, overwrite, options):
        generated.append((audio, output))
        output.write_bytes(b"mp4")
        return output

    monkeypatch.setattr("ai_music_studio.video.generate_video", generate)
    results = generate_variation_videos(song)
    assert results == [primary, song / "output" / "video_01.mp4"]
    assert generated == [
        (song / "output" / "song_01.wav", song / "output" / "video_01.mp4")
    ]
