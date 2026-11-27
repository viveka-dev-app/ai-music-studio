import json
from pathlib import Path

from ai_music_studio.cli import main
from ai_music_studio.exceptions import VideoGenerationError


def _album(tmp_path: Path) -> Path:
    album = tmp_path / "album"
    album.mkdir()
    (album / "album.yaml").write_text(
        "album:\n  title: Test\nsongs:\n"
        "  - id: '01'\n    folder: first\n    title: First\n"
        "  - id: '02'\n    folder: second\n    title: Second\n",
        encoding="utf-8",
    )
    return album


def test_video_album_renders_every_song_in_manifest_order(tmp_path, monkeypatch, capsys):
    album = _album(tmp_path)
    calls = []

    def render(song_dir, *, overwrite, options):
        calls.append((song_dir.name, overwrite, options.fps))
        return [song_dir / "output" / "video.mp4"]

    monkeypatch.setattr("ai_music_studio.cli.generate_variation_videos", render)
    assert main(["video", str(album), "--force", "--fps", "24"]) == 0
    assert calls == [("first", True, 24), ("second", True, 24)]
    assert "2 succeeded, 0 failed" in capsys.readouterr().out


def test_video_album_continues_after_song_failure(tmp_path, monkeypatch, capsys):
    album = _album(tmp_path)
    calls = []

    def render(song_dir, *, overwrite, options):
        calls.append(song_dir.name)
        if song_dir.name == "first":
            raise VideoGenerationError("No scene images")
        return [song_dir / "output" / "video.mp4"]

    monkeypatch.setattr("ai_music_studio.cli.generate_variation_videos", render)
    assert main(["video", str(album)]) == 2
    assert calls == ["first", "second"]
    output = capsys.readouterr()
    assert "1 succeeded, 1 failed" in output.out
    assert "first" in output.err and "No scene images" in output.err


def test_video_album_rejects_song_specific_output(tmp_path, capsys):
    album = _album(tmp_path)
    assert main(["video", str(album), "--output", str(tmp_path / "video.mp4")]) == 2
    assert "apply to one song" in capsys.readouterr().err


def test_video_album_json_renders_track_folders(tmp_path, monkeypatch, capsys):
    album = tmp_path / "album"
    album.mkdir()
    (album / "album.json").write_text(
        json.dumps({"tracks": [
            {"number": 1, "folder": "01-first"},
            {"number": 2, "folder": "02-second"},
        ]}),
        encoding="utf-8",
    )
    calls = []

    def render(song_dir, *, overwrite, options):
        calls.append(song_dir.name)
        return [song_dir / "output" / "video.mp4"]

    monkeypatch.setattr("ai_music_studio.cli.generate_variation_videos", render)
    assert main(["video", str(album)]) == 0
    assert calls == ["01-first", "02-second"]
    assert "2 succeeded, 0 failed" in capsys.readouterr().out
