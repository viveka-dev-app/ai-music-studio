from ai_music_studio.audio_validation import validate_audio


def test_missing_audio_is_invalid(tmp_path):
    report = validate_audio(tmp_path / "missing.mp3")
    assert report["valid"] is False

