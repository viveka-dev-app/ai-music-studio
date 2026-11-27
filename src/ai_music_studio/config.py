from __future__ import annotations

import os
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

import yaml

from .exceptions import ConfigurationError

FORMATS = {"flac", "mp3", "opus", "aac", "wav", "wav32"}
BITRATES = {"128k", "192k", "256k", "320k"}
SAMPLE_RATES = {44100, 48000}
TIME_SIGNATURES = {"", "2", "3", "4", "6", "N/A"}


def load_dotenv(path: Path = Path(".env")) -> None:
    if not path.exists():
        return
    for raw in path.read_text(encoding="utf-8-sig").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def _int_env(name: str, default: int) -> int:
    try:
        return int(os.getenv(name, str(default)))
    except ValueError as exc:
        raise ConfigurationError(f"{name} must be an integer") from exc


@dataclass(slots=True)
class Settings:
    url: str
    username: str | None
    password: str | None
    api_key: str | None
    output_dir: Path
    default_audio_format: str
    default_mp3_bitrate: str
    default_sample_rate: int
    default_duration: int
    connect_timeout: int = 30
    generation_timeout: int = 900
    retries: int = 3

    @classmethod
    def from_env(cls, **overrides: Any) -> Settings:
        load_dotenv()
        values = {
            "url": os.getenv("ACE_STEP_URL", "https://1g0niglz3q8nc9-8001.proxy.runpod.net"),
            "username": os.getenv("ACE_STEP_USERNAME") or None,
            "password": os.getenv("ACE_STEP_PASSWORD") or None,
            "api_key": os.getenv("ACE_STEP_API_KEY") or None,
            "output_dir": Path(os.getenv("OUTPUT_DIR", "output")),
            "default_audio_format": os.getenv("DEFAULT_AUDIO_FORMAT", "mp3"),
            "default_mp3_bitrate": os.getenv("DEFAULT_MP3_BITRATE", "192k"),
            "default_sample_rate": _int_env("DEFAULT_SAMPLE_RATE", 48000),
            "default_duration": _int_env("DEFAULT_DURATION", 240),
            "connect_timeout": _int_env("ACE_STEP_CONNECT_TIMEOUT", 30),
            "generation_timeout": _int_env("ACE_STEP_GENERATION_TIMEOUT", 900),
            "retries": _int_env("ACE_STEP_RETRIES", 3),
        }
        values.update({k: v for k, v in overrides.items() if v is not None})
        obj = cls(**values)
        obj.validate()
        return obj

    def validate(self) -> None:
        if not self.url.startswith(("http://", "https://")):
            raise ConfigurationError("ACE_STEP_URL must be an HTTP(S) URL")
        if self.default_audio_format not in FORMATS:
            raise ConfigurationError(f"Unsupported format: {self.default_audio_format}")
        if self.default_mp3_bitrate not in BITRATES:
            raise ConfigurationError(f"Unsupported MP3 bitrate: {self.default_mp3_bitrate}")
        if type(self.default_sample_rate) is not int or self.default_sample_rate not in SAMPLE_RATES:
            raise ConfigurationError("Sample rate must be integer 44100 or 48000")
        if self.username and not self.password:
            raise ConfigurationError("ACE_STEP_PASSWORD is required with ACE_STEP_USERNAME")

    def safe_dict(self) -> dict[str, Any]:
        result = asdict(self)
        result["password"] = "***" if self.password else None
        result["api_key"] = "***" if self.api_key else None
        result["output_dir"] = str(self.output_dir)
        return result


@dataclass(slots=True)
class SongConfig:
    title: str
    language: str
    lyrics: str
    style: str
    duration: int = 240
    bpm: float = 76
    musical_key: str = ""
    time_signature: str = "4"
    instrumental: bool = False
    seed: int | None = None
    variations: int = 1
    audio_format: str = "mp3"
    mp3_bitrate: str = "192k"
    sample_rate: int = 48000
    inference_steps: int = 8
    guidance_scale: float = 7.0
    normalize: bool = False

    def validate(self) -> None:
        if not self.title or not self.style:
            raise ConfigurationError("Song title and style are required")
        if not self.instrumental and not self.lyrics:
            raise ConfigurationError("Lyrics are required for vocal songs")
        if self.time_signature not in TIME_SIGNATURES:
            raise ConfigurationError(f"Unsupported time signature: {self.time_signature}")
        if self.audio_format not in FORMATS or self.mp3_bitrate not in BITRATES:
            raise ConfigurationError("Unsupported audio format or bitrate")
        if type(self.sample_rate) is not int or self.sample_rate not in SAMPLE_RATES:
            raise ConfigurationError("sample_rate must be integer 44100 or 48000")
        if not 1 <= self.variations <= 8 or self.duration <= 0:
            raise ConfigurationError("variations must be 1..8 and duration must be positive")

    @classmethod
    def from_yaml(cls, path: Path, defaults: Settings | None = None) -> SongConfig:
        data = yaml.safe_load(path.read_text(encoding="utf-8-sig")) or {}
        if "lyrics_file" in data:
            data["lyrics"] = (path.parent / data.pop("lyrics_file")).read_text(encoding="utf-8-sig")
        if defaults:
            data.setdefault("duration", defaults.default_duration)
            data.setdefault("audio_format", defaults.default_audio_format)
            data.setdefault("mp3_bitrate", defaults.default_mp3_bitrate)
            data.setdefault("sample_rate", defaults.default_sample_rate)
        obj = cls(**data)
        obj.validate()
        return obj

