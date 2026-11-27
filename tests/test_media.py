from datetime import date

from ai_music_studio import media
from ai_music_studio.video import _audio_files, _scene_assets, generate_variation_videos
from ai_music_studio.youtube import plan_uploads


def test_album_assets_resolve_from_ignored_media_mirror(tmp_path, monkeypatch):
    monkeypatch.setattr(media, "PROJECT_ROOT", tmp_path)
    monkeypatch.setattr(media, "MEDIA_ROOT", tmp_path / "media")
    song = tmp_path / "albums" / "record" / "song"
    song.mkdir(parents=True)
    audio = tmp_path / "media" / "albums" / "record" / "song" / "output" / "song.wav"
    image = tmp_path / "media" / "albums" / "record" / "song" / "images" / "01.png"
    video = audio.parent / "video.mp4"
    audio.parent.mkdir(parents=True)
    image.parent.mkdir(parents=True)
    audio.write_bytes(b"audio")
    image.write_bytes(b"image")
    video.write_bytes(b"video")
    (song / "output").mkdir()
    (song / "output" / "song.ass").write_text("subtitles", encoding="utf-8")

    assert _audio_files(song) == [audio]
    assert _scene_assets(song, 10)[0].path == image
    assert media.existing_media(song / "output" / "video.mp4") == video


def test_video_render_targets_media_mirror(tmp_path, monkeypatch):
    monkeypatch.setattr(media, "PROJECT_ROOT", tmp_path)
    monkeypatch.setattr(media, "MEDIA_ROOT", tmp_path / "media")
    song = tmp_path / "albums" / "record" / "song"
    song.mkdir(parents=True)
    audio = tmp_path / "media" / "albums" / "record" / "song" / "output" / "song.wav"
    audio.parent.mkdir(parents=True)
    audio.write_bytes(b"audio")
    calls = []

    def render(song_dir, *, audio, output, overwrite, options):
        calls.append((audio, output))
        return output

    monkeypatch.setattr("ai_music_studio.video.generate_video", render)
    assert generate_variation_videos(song) == [audio.parent / "video.mp4"]
    assert calls == [(audio, audio.parent / "video.mp4")]


def test_youtube_plan_finds_moved_video_and_thumbnail(tmp_path, monkeypatch):
    monkeypatch.setattr(media, "PROJECT_ROOT", tmp_path)
    monkeypatch.setattr(media, "MEDIA_ROOT", tmp_path / "media")
    song = tmp_path / "albums" / "record" / "song"
    song.mkdir(parents=True)
    video = tmp_path / "media" / "albums" / "record" / "song" / "output" / "video.mp4"
    thumbnail = video.parent.parent / "thumbnail.png"
    video.parent.mkdir(parents=True)
    video.write_bytes(b"video")
    thumbnail.write_bytes(b"image")
    manifest = song.parent / "album.yaml"
    manifest.write_text("album:\n  title: Record\nsongs:\n  - id: '1'\n    folder: song\n    title: Song\n    youtube: true\n", encoding="utf-8")

    planned = plan_uploads(manifest, date(2026, 12, 1))
    assert planned[0].video == video
    assert planned[0].thumbnail == thumbnail
