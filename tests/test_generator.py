import pytest

from ai_music_studio.config import Settings, SongConfig
from ai_music_studio.exceptions import GenerationError
from ai_music_studio.generator import SongGenerator


def test_failed_generation_records_state(tmp_path):
    class BadClient:
        def generate(self, song):
            raise GenerationError("nope")
    settings = Settings("https://x", None, None, None, tmp_path, "mp3", "192k", 48000, 240)
    target = tmp_path / "song"
    with pytest.raises(GenerationError):
        SongGenerator(settings, BadClient()).generate(SongConfig("T", "te", "L", "S"), target)
    assert '"state": "failed"' in (target / "generation_state.json").read_text()


def test_album_generation_keeps_state_beside_manifest(tmp_path):
    class BadClient:
        def generate(self, song):
            raise GenerationError("nope")

    settings = Settings("https://x", None, None, None, tmp_path, "mp3", "192k", 48000, 240)
    media_output = tmp_path / "media" / "album" / "song" / "output"
    record_dir = tmp_path / "album" / "song" / "output"
    with pytest.raises(GenerationError):
        SongGenerator(settings, BadClient()).generate(
            SongConfig("T", "te", "L", "S"), media_output,
            consolidated_record=True, record_dir=record_dir,
        )
    assert '"state": "failed"' in (record_dir / "generation.json").read_text()
    assert not (media_output / "generation.json").exists()

