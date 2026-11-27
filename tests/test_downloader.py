
import pytest

from ai_music_studio.downloader import atomic_copy_audio, find_audio_files
from ai_music_studio.exceptions import DownloadError


def test_nested_path_extraction(tmp_path):
    audio = tmp_path / "x.mp3"
    audio.write_bytes(b"ID3" + b"x" * 200)
    assert list(find_audio_files(({}, [str(audio)]))) == [audio]


def test_download_rejects_non_audio(tmp_path):
    source = tmp_path / "bad.mp3"
    source.write_bytes(b"x" * 200)
    with pytest.raises(DownloadError):
        atomic_copy_audio(source, tmp_path / "out.mp3")

