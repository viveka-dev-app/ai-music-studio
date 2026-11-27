from __future__ import annotations

import argparse
import json
import platform
import shutil
import sys
from datetime import UTC, date, datetime
from pathlib import Path

from .album import AlbumGenerator, AlbumManifest
from .audio_validation import ffmpeg_available, validate_audio
from .client import AceStepClient, sanitize
from .config import Settings, SongConfig
from .exceptions import StudioError
from .generator import SongGenerator
from .logging_config import configure_logging
from .metadata import atomic_json
from .video import VideoOptions, generate_variation_videos, generate_video
from .youtube import inspect_youtube_channel, plan_uploads, upload_album


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(prog="ai-music-studio")
    root.add_argument("--url", help="Override ACE_STEP_URL")
    root.add_argument("--output-dir", type=Path)
    root.add_argument("--verbose", action="store_true")
    commands = root.add_subparsers(dest="command", required=True)
    commands.add_parser("doctor")
    commands.add_parser("inspect-api")
    gen = commands.add_parser("generate")
    gen.add_argument("--config", type=Path, required=True)
    gen.add_argument("--force", action="store_true", help="Overwrite existing variation files")
    album = commands.add_parser("album")
    album_sub = album.add_subparsers(dest="album_command", required=True)
    for name in ("generate", "resume"):
        cmd = album_sub.add_parser(name)
        cmd.add_argument("manifest", type=Path)
        cmd.add_argument("--force", action="store_true")
    val = commands.add_parser("validate")
    val.add_argument("path", type=Path)
    video = commands.add_parser(
        "video", help="Render song audio with scene images or clips, storyboard timing, and optional ASS"
    )
    video.add_argument("song_dir", type=Path, help="Song directory or album directory with album.yaml or album.json")
    video.add_argument("--audio", type=Path, help="Use this approved WAV or other audio file")
    video.add_argument("--output", type=Path)
    video.add_argument("--force", action="store_true")
    video.add_argument("--width", type=int, default=1920)
    video.add_argument("--height", type=int, default=1080)
    video.add_argument("--fps", type=int, default=30)
    video.add_argument("--transition", type=float, default=1.0, metavar="SECONDS")
    youtube = commands.add_parser("youtube", help="Upload selected album videos to YouTube")
    youtube.add_argument("manifest", type=Path)
    youtube.add_argument("--start-date", type=date.fromisoformat, required=True, metavar="YYYY-MM-DD")
    youtube.add_argument("--days-gap", type=int, default=2, metavar="DAYS",
                         help="Days between song publication dates (default: 2)")
    youtube.add_argument("--client-secrets", type=Path)
    youtube.add_argument("--token-file", type=Path)
    youtube.add_argument("--channel-id", help="Require this authenticated channel ID or @handle")
    youtube.add_argument("--reauthorize", action="store_true",
                         help="Choose a YouTube channel again instead of reusing the saved token")
    youtube.add_argument("--dry-run", action="store_true")
    channel = commands.add_parser("youtube-channel", help="Inspect the OAuth-bound YouTube channel")
    channel.add_argument("--expected", help="Required channel ID or @handle to verify")
    channel.add_argument("--client-secrets", type=Path)
    channel.add_argument("--token-file", type=Path)
    channel.add_argument("--reauthorize", action="store_true")
    return root


def _settings(args: argparse.Namespace) -> Settings:
    return Settings.from_env(url=args.url, output_dir=args.output_dir)


def _video_album_songs(album_dir: Path) -> list[Path] | None:
    yaml_manifest = album_dir / "album.yaml"
    if yaml_manifest.is_file():
        return [song.directory for song in AlbumManifest.load(yaml_manifest).songs]
    json_manifest = album_dir / "album.json"
    if json_manifest.is_file():
        try:
            tracks = json.loads(json_manifest.read_text(encoding="utf-8-sig"))["tracks"]
            folders = [track["folder"] for track in tracks]
            if not folders or not all(isinstance(folder, str) and folder for folder in folders):
                raise ValueError("tracks must contain song folders")
            return [album_dir / folder for folder in folders]
        except (OSError, KeyError, TypeError, ValueError, json.JSONDecodeError) as exc:
            raise ValueError(f"Invalid album manifest {json_manifest}: {exc}") from exc
    return None


def doctor(settings: Settings) -> int:
    checks = {
        "python": {"ok": sys.version_info >= (3, 11), "value": platform.python_version()},
        "ffmpeg": {"ok": ffmpeg_available(), "value": shutil.which("ffmpeg") or "not found"},
        "authentication": {"ok": bool(settings.api_key or (settings.username and settings.password)), "value": "configured" if settings.api_key or settings.password else "not configured"},
        "output_directory": {"ok": True, "value": str(settings.output_dir)},
    }
    try:
        res = AceStepClient(settings).inspect_api()
        print(json.dumps(res, indent=2))
        checks["api"] = {"ok": True, "value": "reachable"}
    except Exception as exc:  # noqa: BLE001 - doctor must report arbitrary client failures
        checks["api"] = {"ok": False, "value": f"{type(exc).__name__}: {exc}"}
    print(json.dumps(checks, indent=2))
    return 0 if all(c["ok"] for c in checks.values()) else 1


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    configure_logging(args.verbose)
    try:
        settings = _settings(args)
        if args.command == "doctor":
            return doctor(settings)
        if args.command == "inspect-api":
            schema = AceStepClient(settings).inspect_api()
            stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
            path = Path("logs") / f"api_schema_{stamp}.json"
            atomic_json(path, {"endpoint": settings.url, "schema": sanitize(schema)})
            print(path)
            return 0
        if args.command == "generate":
            outputs = SongGenerator(settings).generate(SongConfig.from_yaml(args.config, settings), overwrite=args.force)
            print("\n".join(str(p) for p in outputs))
            return 0
        if args.command == "album":
            manifest = AlbumManifest.load(args.manifest)
            report = AlbumGenerator(settings).run(manifest, resume=args.album_command == "resume", force=args.force)
            print(json.dumps(report["summary"], indent=2))
            return 0 if not report["summary"].get("failed") else 2
        if args.command == "validate":
            files = [args.path] if args.path.is_file() else [p for p in args.path.rglob("*") if p.suffix.lower() in {".mp3", ".wav", ".flac", ".aac", ".opus"}]
            reports = [validate_audio(p) for p in files]
            print(json.dumps(reports, indent=2))
            return 0 if reports and all(r["valid"] for r in reports) else 1
        if args.command == "video":
            options = VideoOptions(
                width=args.width,
                height=args.height,
                fps=args.fps,
                transition_seconds=args.transition,
            )
            album_songs = _video_album_songs(args.song_dir)
            if album_songs is not None:
                if args.output or args.audio:
                    raise ValueError("--audio and --output apply to one song; use a song directory")
                options.validate()
                failed = 0
                for song_dir in album_songs:
                    try:
                        results = generate_variation_videos(
                            song_dir, overwrite=args.force, options=options
                        )
                        print("\n".join(str(result) for result in results), flush=True)
                    except (StudioError, OSError, ValueError) as exc:
                        failed += 1
                        print(f"ERROR: {song_dir}: {exc}", file=sys.stderr)
                print(f"Album video render: {len(album_songs) - failed} succeeded, {failed} failed")
                return 2 if failed else 0
            if args.output or args.audio:
                results = [generate_video(
                    args.song_dir,
                    audio=args.audio,
                    output=args.output,
                    overwrite=args.force,
                    options=options,
                )]
            else:
                results = generate_variation_videos(
                    args.song_dir, overwrite=args.force, options=options
                )
            print("\n".join(str(result) for result in results))
            return 0
        if args.command == "youtube-channel":
            channel_info = inspect_youtube_channel(
                expected=args.expected,
                client_secrets=args.client_secrets,
                token_file=args.token_file,
                reauthorize=args.reauthorize,
            )
            print(json.dumps(channel_info, indent=2))
            return 0
        if args.command == "youtube":
            if args.dry_run:
                plan = plan_uploads(args.manifest, args.start_date, args.days_gap)
                print(json.dumps([
                    {
                        "song_id": item.song_id,
                        "channel": args.channel_id or item.channel,
                        "playlist": {
                            "title": item.playlist.title,
                            "privacy_status": item.playlist.privacy_status,
                        } if item.playlist else None,
                        "file": str(item.video),
                        "title": item.title,
                        "description": item.description,
                        "tags": item.tags,
                        "publish_at": item.publish_at.isoformat(),
                        "thumbnail": str(item.thumbnail) if item.thumbnail else None,
                        "caption": str(item.caption) if item.caption else None,
                        "language": item.language,
                        "contains_synthetic_media": item.contains_synthetic_media,
                    }
                    for item in plan
                ], indent=2))
            else:
                uploads = upload_album(
                    args.manifest,
                    args.start_date,
                    days_gap=args.days_gap,
                    client_secrets=args.client_secrets,
                    token_file=args.token_file,
                    expected_channel_id=args.channel_id,
                    reauthorize=args.reauthorize,
                )
                print(json.dumps(uploads, indent=2))
            return 0
    except KeyboardInterrupt:
        print("Interrupted; state was preserved.", file=sys.stderr)
        return 130
    except (StudioError, OSError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    return 0

