from __future__ import annotations

import json
import os
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, date, datetime, time, timedelta
from datetime import timezone as fixed_timezone
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

import yaml

from .exceptions import ConfigurationError, StudioError
from .media import existing_media
from .metadata import atomic_json


@dataclass(frozen=True, slots=True)
class YouTubePlaylist:
    title: str
    description: str
    privacy_status: str


@dataclass(frozen=True, slots=True)
class YouTubeUpload:
    song_id: str
    video: Path
    title: str
    description: str
    tags: list[str]
    category_id: str
    publish_at: datetime
    made_for_kids: bool = False
    thumbnail: Path | None = None
    caption: Path | None = None
    language: str | None = None
    contains_synthetic_media: bool = True
    channel: str | None = None
    playlist: YouTubePlaylist | None = None


def _list(value: Any) -> list[str]:
    if value is None:
        return []
    if isinstance(value, str):
        return [value]
    if not isinstance(value, list):
        raise ConfigurationError("YouTube tags must be a list of strings")
    return [str(item) for item in value]


def _timezone(value: str):
    try:
        return ZoneInfo(value)
    except ZoneInfoNotFoundError:
        # Keep the default usable on a fresh Windows Python before tzdata is installed.
        if value == "Asia/Kolkata":
            return fixed_timezone(timedelta(hours=5, minutes=30), name=value)
        raise


def plan_uploads(manifest: Path, start_date: date, days_gap: int = 2) -> list[YouTubeUpload]:
    """Build the ordered upload plan for songs selected in an album manifest."""
    if type(days_gap) is not int or days_gap < 1:
        raise ConfigurationError("YouTube days gap must be a positive integer")
    try:
        source = manifest.read_text(encoding="utf-8-sig")
        data = json.loads(source) if manifest.suffix.lower() == ".json" else yaml.safe_load(source)
        if not isinstance(data, dict):
            raise TypeError("manifest must be an object")
        album = data.get("album", data)
        if not isinstance(album, dict):
            raise TypeError("album must be an object")
        defaults = data.get("youtube", {}) or {}
        if not isinstance(defaults, dict):
            raise TypeError("youtube must be an object")
        playlist_config = defaults.get("playlist")
        if playlist_config is not None and not isinstance(playlist_config, dict):
            raise TypeError("youtube.playlist must be an object")
        playlist = None
        if playlist_config is not None:
            title = str(playlist_config.get("title", "")).strip()
            privacy = str(playlist_config.get("privacy_status", "public"))
            if not title or len(title) > 150 or privacy not in {"public", "unlisted", "private"}:
                raise ValueError("youtube.playlist needs a title and valid privacy_status")
            playlist = YouTubePlaylist(
                title=title,
                description=str(playlist_config.get("description", "")),
                privacy_status=privacy,
            )
        publish_time = time.fromisoformat(str(defaults.get("publish_time", "18:00")))
        timezone = _timezone(str(defaults.get("timezone", "Asia/Kolkata")))
        album_title = str(album["title"])
        songs = data.get("songs", data.get("tracks", []))
        if not isinstance(songs, list):
            raise TypeError("songs/tracks must be a list")
    except (OSError, KeyError, TypeError, ValueError, yaml.YAMLError, ZoneInfoNotFoundError) as exc:
        raise ConfigurationError(f"Invalid YouTube configuration in {manifest}: {exc}") from exc

    album_tags = _list(defaults.get("tags"))
    result: list[YouTubeUpload] = []
    for song in songs:
        if not isinstance(song, dict):
            raise ConfigurationError("Each song/track must be an object")
        config = song.get("youtube", {})
        if config is True:
            config = {"selected": True}
        if not isinstance(config, dict) or not config.get("selected", False):
            continue
        song_id = str(song.get("id", song.get("number", "")))
        if not song_id:
            raise ConfigurationError("Selected song is missing id/number")
        folder = manifest.parent / str(song.get("folder", song_id))
        video = existing_media(folder / "output" / str(config.get("video", "video.mp4")))
        song_title = str(config.get("title", song.get("title", song_id))).strip()
        try:
            description = str(config.get(
                "description",
                defaults.get("description", f"{song_title}\n\nFrom the album {album_title}."),
            )).format(song_title=song_title, album_title=album_title)
        except (KeyError, ValueError) as exc:
            raise ConfigurationError(f"Invalid description for song {song_id}: {exc}") from exc
        tags = list(dict.fromkeys(album_tags + _list(config.get("tags"))))
        if not song_title or len(song_title) > 100 or len(description.encode("utf-8")) > 5000:
            raise ConfigurationError(f"Song {song_id} has an empty/long title or description")
        if any(not tag.strip() for tag in tags):
            raise ConfigurationError(f"Song {song_id} has an empty YouTube tag")
        thumbnail = existing_media(folder / str(config.get("thumbnail", "thumbnail.png")))
        caption_name = config.get("caption")
        captions = list((folder / "output").glob("*.srt")) if caption_name is None else []
        if caption_name is None and len(captions) > 1:
            raise ConfigurationError(f"Song {song_id} has multiple SRT captions; set youtube.caption")
        caption = folder / str(caption_name) if caption_name else (captions[0] if captions else None)
        if caption_name and not caption.is_file():
            raise ConfigurationError(f"Selected YouTube caption does not exist: {caption}")
        if config.get("thumbnail") and not thumbnail.is_file():
            raise ConfigurationError(f"Selected YouTube thumbnail does not exist: {thumbnail}")
        if thumbnail.is_file() and (
            thumbnail.suffix.lower() not in {".png", ".jpg", ".jpeg"}
            or not 0 < thumbnail.stat().st_size <= 50 * 1024 * 1024
        ):
            raise ConfigurationError(f"Song {song_id} has an invalid YouTube thumbnail: {thumbnail}")
        if caption and not 0 < caption.stat().st_size <= 100 * 1024 * 1024:
            raise ConfigurationError(f"Song {song_id} has an empty/large caption: {caption}")
        if caption and not (config.get("language") or defaults.get("language") or album.get("language")):
            raise ConfigurationError(f"Song {song_id} needs a language to upload captions")
        local_date = start_date + timedelta(days=days_gap * len(result))
        publish_at = datetime.combine(local_date, publish_time, timezone).astimezone(UTC)
        result.append(YouTubeUpload(
            song_id=song_id,
            video=video,
            title=song_title,
            description=description,
            tags=tags,
            category_id=str(config.get("category_id", defaults.get("category_id", "10"))),
            publish_at=publish_at,
            made_for_kids=bool(config.get("made_for_kids", defaults.get("made_for_kids", False))),
            thumbnail=thumbnail if thumbnail.is_file() else None,
            caption=caption,
            language=str(config.get("language", defaults.get("language", album.get("language", "")))) or None,
            contains_synthetic_media=bool(config.get(
                "contains_synthetic_media", defaults.get("contains_synthetic_media", True)
            )),
            channel=str(defaults.get("channel", "")).strip() or None,
            playlist=playlist,
        ))
    if not result:
        raise ConfigurationError("No songs are selected for YouTube upload")
    missing = [str(item.video) for item in result if not item.video.is_file() or not item.video.stat().st_size]
    if missing:
        raise ConfigurationError("Selected YouTube video(s) do not exist: " + ", ".join(missing))
    return result


def _youtube_service(client_secrets: Path, token_file: Path, *, reauthorize: bool = False) -> Any:
    try:
        from google.auth.transport.requests import Request
        from google.oauth2.credentials import Credentials
        from google_auth_oauthlib.flow import InstalledAppFlow
        from googleapiclient.discovery import build
    except ImportError as exc:
        raise StudioError('Install YouTube support with: pip install -e ".[youtube]"') from exc

    scopes = [
        "https://www.googleapis.com/auth/youtube.upload",
        "https://www.googleapis.com/auth/youtube.force-ssl",
    ]
    credentials = None
    if token_file.exists() and not reauthorize:
        try:
            saved = json.loads(token_file.read_text(encoding="utf-8"))
            granted = saved.get("scopes", [])
            if isinstance(granted, str):
                granted = granted.split()
            if set(scopes).issubset(set(granted)):
                credentials = Credentials.from_authorized_user_file(str(token_file), scopes)
        except (OSError, ValueError, TypeError, AttributeError) as exc:
            raise ConfigurationError(f"Invalid YouTube token file {token_file}: {exc}") from exc
    if credentials and credentials.expired and credentials.refresh_token:
        credentials.refresh(Request())
    if not credentials or not credentials.valid:
        if not client_secrets.is_file():
            raise ConfigurationError(f"YouTube client secrets file not found: {client_secrets}")
        credentials = InstalledAppFlow.from_client_secrets_file(
            str(client_secrets), scopes
        ).run_local_server(port=0)
    token_file.parent.mkdir(parents=True, exist_ok=True)
    token_file.write_text(credentials.to_json(), encoding="utf-8")
    return build("youtube", "v3", credentials=credentials)


def _authenticated_channel(service: Any) -> dict[str, str]:
    response = service.channels().list(part="id,snippet", mine=True).execute(num_retries=3)
    items = response.get("items", [])
    if len(items) != 1 or not items[0].get("id"):
        raise ConfigurationError("Could not identify exactly one authenticated YouTube channel")
    return {"id": items[0]["id"], "title": items[0].get("snippet", {}).get("title", "")}


def _resolve_channel_id(service: Any, expected: str) -> str:
    if expected.startswith("UC"):
        return expected
    if expected.startswith("@"):
        response = service.channels().list(
            part="id,snippet", forHandle=expected
        ).execute(num_retries=3)
        items = response.get("items", [])
        if len(items) != 1 or not items[0].get("id"):
            raise ConfigurationError(f"Could not resolve YouTube channel {expected}")
        return items[0]["id"]
    raise ConfigurationError("Expected YouTube channel must be a UC... ID or @handle")


def inspect_youtube_channel(
    *,
    expected: str | None = None,
    client_secrets: Path | None = None,
    token_file: Path | None = None,
    reauthorize: bool = False,
    service: Any = None,
) -> dict[str, str]:
    """Identify the OAuth-bound channel without uploading a video."""
    if service is None:
        secrets = client_secrets or Path(os.getenv("YOUTUBE_CLIENT_SECRETS", "client_secret.json"))
        token = token_file or Path(os.getenv("YOUTUBE_TOKEN_FILE", ".youtube-token.json"))
        service = _youtube_service(secrets, token, reauthorize=reauthorize)
    actual = _authenticated_channel(service)
    if expected:
        expected_id = _resolve_channel_id(service, expected)
        if actual["id"] != expected_id:
            raise ConfigurationError(
                f"Authenticated YouTube channel is {actual['title']} ({actual['id']}), "
                f"expected {expected} ({expected_id}). Reauthorize with the intended channel "
                "before uploading"
            )
    return actual


def upload_album(
    manifest: Path,
    start_date: date,
    *,
    days_gap: int = 2,
    client_secrets: Path | None = None,
    token_file: Path | None = None,
    expected_channel_id: str | None = None,
    reauthorize: bool = False,
    service: Any = None,
    progress: Callable[[str], None] = print,
) -> list[dict[str, Any]]:
    plan = plan_uploads(manifest, start_date, days_gap)
    expected_channel = expected_channel_id or plan[0].channel
    if not expected_channel:
        raise ConfigurationError(
            "Set youtube.channel to a UC... ID or @handle, or pass --channel-id"
        )
    record_file = manifest.parent / "youtube_uploads.json"
    try:
        state = json.loads(record_file.read_text(encoding="utf-8")) if record_file.exists() else {}
        records = state.setdefault("uploads", [])
        if not isinstance(records, list) or any(not isinstance(row, dict) for row in records):
            raise ValueError("uploads must be a list of records")
    except (OSError, ValueError, AttributeError) as exc:
        raise ConfigurationError(f"Invalid YouTube upload record {record_file}: {exc}") from exc
    completed = {str(row.get("song_id")): row for row in records}
    for item in plan:
        prior = completed.get(item.song_id)
        if prior and (
            prior.get("file") != str(item.video)
            or prior.get("publish_at") != item.publish_at.isoformat().replace("+00:00", "Z")
            or prior.get("title") != item.title
        ):
            raise ConfigurationError(
                f"Song {item.song_id} was already uploaded with different details; "
                f"review {record_file} before continuing"
            )
    expired = [item.song_id for item in plan if (
        item.song_id not in completed and item.publish_at <= datetime.now(UTC)
    )]
    if expired:
        raise ConfigurationError(
            "YouTube publish times must be in the future: " + ", ".join(expired)
        )
    if service is None:
        secrets = client_secrets or Path(os.getenv("YOUTUBE_CLIENT_SECRETS", "client_secret.json"))
        token = token_file or Path(os.getenv("YOUTUBE_TOKEN_FILE", ".youtube-token.json"))
        service = _youtube_service(secrets, token, reauthorize=reauthorize)
    actual_channel = inspect_youtube_channel(expected=expected_channel, service=service)
    progress(f"Authenticated YouTube channel: {actual_channel['title']} ({actual_channel['id']})")
    for item in plan:
        prior = completed.get(item.song_id)
        if prior and not prior.get("channel_id"):
            raise ConfigurationError(
                f"Existing upload record for {item.song_id} has no verified channel ID. "
                f"Review {record_file} and the uploaded video before retrying"
            )
        if prior and prior["channel_id"] != actual_channel["id"]:
            raise ConfigurationError(
                f"Existing upload record for {item.song_id} belongs to "
                f"{prior['channel_id']}, not {actual_channel['id']}"
            )
    for item in plan:
        prior = completed.get(item.song_id)
        if not prior:
            continue
        try:
            response = service.videos().list(
                part="id,snippet", id=prior["video_id"]
            ).execute(num_retries=3)
        except Exception as exc:
            from googleapiclient.errors import HttpError

            if not isinstance(exc, HttpError) or not _is_missing_video_error(exc):
                raise
            response = {"items": []}
        videos = response.get("items", [])
        if videos and videos[0].get("snippet", {}).get("channelId") != actual_channel["id"]:
            raise ConfigurationError(
                f"Recorded video {prior['video_id']} is not owned by {actual_channel['id']}"
            )
        if not videos:
            progress(f"Recorded video {prior['video_id']} for {item.song_id} is missing; uploading again")
            state.setdefault("removed_uploads", []).append({
                **prior, "removed_reason": "video_missing_on_youtube",
            })
            records.remove(prior)
            del completed[item.song_id]
            atomic_json(record_file, state)
    pending = [item for item in plan if item.song_id not in completed]
    expired = [item.song_id for item in pending if item.publish_at <= datetime.now(UTC)]
    if expired:
        raise ConfigurationError(
            "YouTube publish times must be in the future: " + ", ".join(expired)
        )
    unfinished = [item for item in plan if item.song_id in completed and (
        (item.thumbnail and not completed[item.song_id].get("thumbnail_uploaded"))
        or (item.caption and not completed[item.song_id].get("caption_uploaded"))
    )]
    playlist = plan[0].playlist
    playlist_id = (
        _ensure_playlist(service, playlist, actual_channel["id"], state, record_file, progress)
        if playlist else None
    )
    playlist_pending = bool(playlist_id and any(
        completed[item.song_id].get("playlist_id") != playlist_id
        for item in plan if item.song_id in completed
    ))
    if not pending and not unfinished and not playlist_pending:
        for item in plan:
            progress(f"Already uploaded {item.song_id}: {completed[item.song_id].get('url', '')}")
        return records
    try:
        from googleapiclient.http import MediaFileUpload
    except ImportError as exc:
        raise StudioError('Install YouTube support with: pip install -e ".[youtube]"') from exc

    for item in pending:
        snippet = {
            "title": item.title,
            "description": item.description,
            "tags": item.tags,
            "categoryId": item.category_id,
        }
        if item.language:
            snippet["defaultLanguage"] = item.language
            snippet["defaultAudioLanguage"] = item.language
        body = {
            "snippet": snippet,
            "status": {
                "privacyStatus": "private",
                "publishAt": item.publish_at.isoformat().replace("+00:00", "Z"),
                "selfDeclaredMadeForKids": item.made_for_kids,
                "containsSyntheticMedia": item.contains_synthetic_media,
            },
        }
        progress(f"Uploading {item.video.name}; publishes {body['status']['publishAt']}")
        request = service.videos().insert(
            part="snippet,status",
            body=body,
            media_body=MediaFileUpload(str(item.video), chunksize=8 * 1024 * 1024, resumable=True),
        )
        response = request.execute(num_retries=3)
        if not response or not response.get("id"):
            raise StudioError(f"YouTube did not return a video ID for {item.song_id}")
        record = {
            "song_id": item.song_id,
            "video_id": response["id"],
            "channel_id": actual_channel["id"],
            "file": str(item.video),
            "title": item.title,
            "publish_at": body["status"]["publishAt"],
            "url": f"https://youtu.be/{response['id']}",
            "thumbnail_uploaded": False,
            "caption_uploaded": False,
        }
        records.append(record)
        atomic_json(record_file, state)
        _finish_assets(service, item, record, record_file, state, progress)
        if playlist_id:
            _finish_playlist_item(service, playlist_id, record, record_file, state, progress)
    for item in plan:
        if item.song_id in completed:
            progress(f"Already uploaded {item.song_id}: {completed[item.song_id].get('url', '')}")
            _finish_assets(service, item, completed[item.song_id], record_file, state, progress)
            if playlist_id:
                _finish_playlist_item(
                    service, playlist_id, completed[item.song_id], record_file, state, progress
                )
    return records


def _is_missing_video_error(error: Any) -> bool:
    if error.resp.status != 404:
        return False
    try:
        details = json.loads(error.content)
    except (TypeError, ValueError):
        return False
    return any(
        detail.get("reason") == "videoNotFound"
        for detail in details.get("error", {}).get("errors", [])
    )


def _finish_assets(
    service: Any,
    item: YouTubeUpload,
    record: dict[str, Any],
    record_file: Path,
    state: dict[str, Any],
    progress: Callable[[str], None],
) -> None:
    from googleapiclient.http import MediaFileUpload

    if item.thumbnail and not record.get("thumbnail_uploaded"):
        progress(f"Uploading thumbnail for {item.song_id}")
        service.thumbnails().set(
            videoId=record["video_id"],
            media_body=MediaFileUpload(str(item.thumbnail)),
        ).execute(num_retries=3)
        record["thumbnail_uploaded"] = True
        atomic_json(record_file, state)
    if item.caption and not record.get("caption_uploaded"):
        if not item.language:
            raise ConfigurationError(f"Song {item.song_id} needs a language to upload captions")
        progress(f"Uploading captions for {item.song_id}")
        service.captions().insert(
            part="snippet",
            body={"snippet": {
                "videoId": record["video_id"],
                "language": item.language,
                "name": "Lyrics",
                "isDraft": False,
            }},
            media_body=MediaFileUpload(str(item.caption), mimetype="application/octet-stream"),
        ).execute(num_retries=3)
        record["caption_uploaded"] = True
        atomic_json(record_file, state)


def _ensure_playlist(
    service: Any,
    playlist: YouTubePlaylist,
    channel_id: str,
    state: dict[str, Any],
    record_file: Path,
    progress: Callable[[str], None],
) -> str:
    saved = state.get("playlist")
    if saved:
        if not isinstance(saved, dict) or any(
            saved.get(key) != value for key, value in {
                "title": playlist.title,
                "description": playlist.description,
                "privacy_status": playlist.privacy_status,
                "channel_id": channel_id,
            }.items()
        ) or not saved.get("id"):
            raise ConfigurationError(f"Playlist configuration differs from {record_file}")
        response = service.playlists().list(part="snippet", id=saved["id"]).execute(num_retries=3)
        items = response.get("items", [])
        if len(items) != 1 or items[0].get("snippet", {}).get("channelId") != channel_id:
            raise ConfigurationError(f"Saved playlist is unavailable on this channel: {saved['id']}")
        return saved["id"]
    progress(f"Creating {playlist.privacy_status} playlist: {playlist.title}")
    response = service.playlists().insert(
        part="snippet,status",
        body={
            "snippet": {"title": playlist.title, "description": playlist.description},
            "status": {"privacyStatus": playlist.privacy_status},
        },
    ).execute(num_retries=3)
    if not response or not response.get("id"):
        raise StudioError(f"YouTube did not return a playlist ID for {playlist.title}")
    state["playlist"] = {
        "id": response["id"],
        "title": playlist.title,
        "description": playlist.description,
        "privacy_status": playlist.privacy_status,
        "channel_id": channel_id,
    }
    atomic_json(record_file, state)
    return response["id"]


def _finish_playlist_item(
    service: Any,
    playlist_id: str,
    record: dict[str, Any],
    record_file: Path,
    state: dict[str, Any],
    progress: Callable[[str], None],
) -> None:
    if record.get("playlist_id") == playlist_id:
        return
    if record.get("playlist_id"):
        raise ConfigurationError(f"Video {record['video_id']} has a different saved playlist")
    response = service.playlistItems().list(
        part="snippet", playlistId=playlist_id, videoId=record["video_id"], maxResults=1
    ).execute(num_retries=3)
    if not response.get("items"):
        progress(f"Adding {record['song_id']} to playlist {playlist_id}")
        service.playlistItems().insert(
            part="snippet",
            body={"snippet": {
                "playlistId": playlist_id,
                "resourceId": {"kind": "youtube#video", "videoId": record["video_id"]},
            }},
        ).execute(num_retries=3)
    record["playlist_id"] = playlist_id
    atomic_json(record_file, state)
