from __future__ import annotations

import os
import shutil
import tempfile
from collections.abc import Iterator
from pathlib import Path
from typing import Any

from .exceptions import DownloadError

AUDIO_SUFFIXES = {".mp3", ".wav", ".flac", ".aac", ".opus", ".m4a", ".ogg"}


def find_audio_files(value: Any) -> Iterator[Path]:
    if isinstance(value, (str, Path)):
        path = Path(str(value))
        if path.is_file() and path.suffix.lower() in AUDIO_SUFFIXES:
            yield path
    elif isinstance(value, dict):
        preferred = value.get("path") or value.get("url")
        if preferred:
            yield from find_audio_files(preferred)
        for key, item in value.items():
            if key not in {"path", "url"}:
                yield from find_audio_files(item)
    elif isinstance(value, (list, tuple)):
        for item in value:
            yield from find_audio_files(item)


def _looks_like_audio(path: Path) -> bool:
    header = path.read_bytes()[:12]
    return header.startswith((b"ID3", b"RIFF", b"fLaC", b"OggS")) or header[:2] in {
        b"\xff\xfb", b"\xff\xf3", b"\xff\xf2",
    }


def atomic_copy_audio(source: Path, destination: Path) -> Path:
    if not source.is_file():
        raise DownloadError(f"Generated audio source is missing: {source}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(prefix=destination.name + ".", suffix=".part", dir=destination.parent)
    os.close(fd)
    temp = Path(temp_name)
    try:
        shutil.copy2(source, temp)
        if temp.stat().st_size < 128 or not _looks_like_audio(temp):
            raise DownloadError(f"Downloaded file does not appear to be audio: {source.name}")
        temp.replace(destination)
    finally:
        temp.unlink(missing_ok=True)
    return destination

