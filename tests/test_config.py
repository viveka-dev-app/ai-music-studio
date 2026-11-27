import pytest

from ai_music_studio.config import ConfigurationError, SongConfig


def song(**changes):
    values = {"title": "Test", "language": "te", "lyrics": "lyrics", "style": "style"}
    values.update(changes)
    return SongConfig(**values)


def test_sample_rate_requires_integer():
    with pytest.raises(ConfigurationError):
        song(sample_rate="48000").validate()


def test_valid_song():
    song(sample_rate=48000).validate()

