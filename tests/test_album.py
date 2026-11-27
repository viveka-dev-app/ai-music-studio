import json

from ai_music_studio.album import AlbumGenerator, AlbumManifest
from ai_music_studio.config import Settings


def test_manifest_and_resume(tmp_path):
    song_folder = tmp_path / "song"
    song_folder.mkdir()
    (song_folder / "lyrics.txt").write_text("hello", encoding="utf-8")
    (song_folder / "style.txt").write_text("melody", encoding="utf-8")
    (song_folder / "metadata.json").write_text('{"title":"Song"}', encoding="utf-8")
    manifest_file = tmp_path / "album.yaml"
    manifest_file.write_text("""album:\n  title: Rain\n  language: te\nsongs:\n  - id: '01'\n    folder: song\n    title: Song\n""", encoding="utf-8")
    manifest = AlbumManifest.load(manifest_file)
    assert manifest.songs[0].lyrics == "hello"
    output = tmp_path / "out"
    state = song_folder / "output" / "generation.json"
    state.parent.mkdir(parents=True)
    state.write_text(json.dumps({"state": "completed"}), encoding="utf-8")
    settings = Settings("https://x", None, None, None, output, "mp3", "192k", 48000, 240)
    report = AlbumGenerator(settings, song_generator=object()).run(manifest, resume=True)
    assert report["summary"] == {"skipped_completed": 1}

