from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

import yaml

from .config import Settings, SongConfig
from .exceptions import ConfigurationError
from .generator import SongGenerator
from .media import existing_media, media_path
from .metadata import atomic_json, safe_slug, utc_now


@dataclass(slots=True)
class AlbumSong:
    id: str
    title: str
    style: str
    lyrics: str
    language: str
    duration: int
    variations: int = 1
    bpm: float = 76
    musical_key: str = ""
    time_signature: str = "4"
    instrumental: bool = False
    seed: int | None = None
    directory: Path | None = None
    audio_format: str = "wav"
    mp3_bitrate: str = "192k"
    sample_rate: int = 48000


@dataclass(slots=True)
class AlbumManifest:
    title: str
    language: str
    theme: str
    target_duration: int
    songs: list[AlbumSong]
    source: Path

    @classmethod
    def load(cls, path: Path) -> AlbumManifest:
        try:
            data = yaml.safe_load(path.read_text(encoding="utf-8-sig")) or {}
            album = data["album"]
            songs: list[AlbumSong] = []
            seen: set[str] = set()
            for item in data.get("songs", []):
                sid = str(item["id"])
                if sid in seen:
                    raise ConfigurationError(f"Duplicate song id: {sid}")
                seen.add(sid)
                song_folder = path.parent / item.get("folder", safe_slug(item.get("title", sid), "song"))
                file_metadata: dict[str, Any] = {}
                metadata_path = song_folder / "metadata.json"
                if metadata_path.exists():
                    file_metadata = json.loads(metadata_path.read_text(encoding="utf-8-sig"))
                merged = {**file_metadata, **item}
                lyrics = merged.get("lyrics", "")
                lyrics_path = path.parent / merged["lyrics_file"] if merged.get("lyrics_file") else song_folder / "lyrics.txt"
                if lyrics_path.exists():
                    lyrics = lyrics_path.read_text(encoding="utf-8-sig")
                style = merged.get("style", "")
                style_path = song_folder / "style.txt"
                if style_path.exists():
                    style = style_path.read_text(encoding="utf-8-sig").strip()
                songs.append(AlbumSong(
                    id=sid, title=merged["title"], style=style, lyrics=lyrics,
                    language=merged.get("language", album.get("language", "unknown")),
                    duration=int(merged.get("duration", album.get("target_duration", 240))),
                    variations=int(merged.get("variations", 1)), bpm=float(merged.get("bpm", 76)),
                    musical_key=merged.get("musical_key", merged.get("key", "")),
                    time_signature=str(merged.get("time_signature", "4")),
                    instrumental=bool(merged.get("instrumental", False)), seed=merged.get("seed"),
                    directory=song_folder,
                    audio_format=merged.get("audio_format", "wav"),
                    mp3_bitrate=merged.get("mp3_bitrate", "192k"),
                    sample_rate=int(merged.get("sample_rate", 48000)),
                ))
            if not songs:
                raise ConfigurationError("Album manifest contains no songs")
            return cls(album["title"], album.get("language", "unknown"), album.get("theme", ""), int(album.get("target_duration", 240)), songs, path)
        except (KeyError, TypeError, ValueError, yaml.YAMLError) as exc:
            raise ConfigurationError(f"Invalid album manifest {path}: {exc}") from exc


class AlbumGenerator:
    def __init__(self, settings: Settings, song_generator: SongGenerator | None = None):
        self.settings = settings
        self.song_generator = song_generator or SongGenerator(settings)

    def run(self, manifest: AlbumManifest, resume: bool = False, force: bool = False) -> dict[str, Any]:
        root = manifest.source.parent
        root.mkdir(parents=True, exist_ok=True)
        atomic_json(root / "album_manifest.json", {
            "album": {"title": manifest.title, "language": manifest.language, "theme": manifest.theme, "target_duration": manifest.target_duration},
            "songs": [{**asdict(s), "directory": str(s.directory)} for s in manifest.songs], "source": str(manifest.source),
        })
        report: dict[str, Any] = {"album": manifest.title, "started_at": utc_now(), "songs": []}
        for item in manifest.songs:
            song_dir = item.directory or root / safe_slug(item.title, "song")
            output_dir = media_path(song_dir / "output")
            media_path(song_dir / "images").mkdir(parents=True, exist_ok=True)
            output_dir.mkdir(parents=True, exist_ok=True)
            state_path = existing_media(song_dir / "output" / "generation.json")
            if resume and state_path.exists():
                try:
                    state = json.loads(state_path.read_text(encoding="utf-8"))
                    if state.get("state") == "completed":
                        report["songs"].append({"id": item.id, "title": item.title, "state": "skipped_completed"})
                        continue
                    if state.get("state") == "unknown" and not force:
                        report["songs"].append({"id": item.id, "title": item.title, "state": "skipped_unknown", "note": "Use --force only after checking the server"})
                        continue
                except (OSError, json.JSONDecodeError):
                    pass
            song = SongConfig(
                title=item.title, language=item.language, lyrics=item.lyrics, style=item.style,
                duration=item.duration, bpm=item.bpm, musical_key=item.musical_key,
                time_signature=item.time_signature, instrumental=item.instrumental,
                seed=item.seed, variations=item.variations,
                audio_format=item.audio_format,
                mp3_bitrate=item.mp3_bitrate,
                sample_rate=item.sample_rate,
            )
            try:
                outputs = self.song_generator.generate(
                    song, output_dir, overwrite=force, base_name="song", consolidated_record=True,
                    record_dir=song_dir / "output",
                )
                report["songs"].append({"id": item.id, "title": item.title, "state": "completed", "outputs": [p.name for p in outputs]})
            except KeyboardInterrupt:
                report["interrupted_at"] = utc_now()
                atomic_json(root / "album_report.json", report)
                raise
            except Exception as exc:  # noqa: BLE001 - isolate one failed song and continue album
                report["songs"].append({"id": item.id, "title": item.title, "state": "failed", "error": f"{type(exc).__name__}: {exc}"})
        report["completed_at"] = utc_now()
        counts: dict[str, int] = {}
        for song in report["songs"]:
            counts[song["state"]] = counts.get(song["state"], 0) + 1
        report["summary"] = counts
        atomic_json(root / "album_report.json", report)
        return report

