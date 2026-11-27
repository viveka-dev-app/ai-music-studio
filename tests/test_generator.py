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

