import json
from datetime import UTC, date, datetime, timedelta
from unittest.mock import MagicMock

import pytest

from ai_music_studio.cli import main
from ai_music_studio.exceptions import ConfigurationError
from ai_music_studio.youtube import (
    _is_missing_video_error,
    inspect_youtube_channel,
    plan_uploads,
    upload_album,
)


def _manifest(tmp_path, selected="true"):
    for folder in ("one", "two"):
        output = tmp_path / folder / "output"
        output.mkdir(parents=True)
        (output / "video.mp4").write_bytes(b"video")
    path = tmp_path / "album.yaml"
    path.write_text(f"""album:
  title: Rain Songs
youtube:
  channel: UC-test
  timezone: Asia/Kolkata
  publish_time: '18:00'
  tags: [album, telugu]
  description: '{{song_title}} from {{album_title}}'
songs:
  - id: '01'
    folder: one
    title: First
    youtube:
      selected: {selected}
      tags: [romantic]
  - id: '02'
    folder: two
    title: Second
    youtube: true
""", encoding="utf-8")
    return path


def test_plan_schedules_selected_videos_every_other_day(tmp_path):
    plan = plan_uploads(_manifest(tmp_path), date(2026, 12, 1))

    assert [item.song_id for item in plan] == ["01", "02"]
    assert [item.publish_at for item in plan] == [
        datetime(2026, 12, 1, 12, 30, tzinfo=UTC),
        datetime(2026, 12, 3, 12, 30, tzinfo=UTC),
    ]
    assert plan[0].description == "First from Rain Songs"
    assert plan[0].tags == ["album", "telugu", "romantic"]


def test_plan_supports_four_day_spacing(tmp_path):
    plan = plan_uploads(_manifest(tmp_path), date(2026, 12, 1), days_gap=4)

    assert [item.publish_at for item in plan] == [
        datetime(2026, 12, 1, 12, 30, tzinfo=UTC),
        datetime(2026, 12, 5, 12, 30, tzinfo=UTC),
    ]


@pytest.mark.parametrize("days_gap", [0, -1, 1.5, True])
def test_plan_rejects_invalid_spacing(tmp_path, days_gap):
    with pytest.raises(ConfigurationError, match="positive integer"):
        plan_uploads(_manifest(tmp_path), date(2026, 12, 1), days_gap=days_gap)


def test_cli_dry_run_uses_days_gap(tmp_path, capsys):
    path = _manifest(tmp_path)

    assert main(["youtube", str(path), "--start-date", "2026-12-01",
                 "--days-gap", "4", "--dry-run"]) == 0

    rows = json.loads(capsys.readouterr().out)
    assert [row["publish_at"][:10] for row in rows] == ["2026-12-01", "2026-12-05"]


def test_cli_upload_passes_days_gap(tmp_path, monkeypatch, capsys):
    path = _manifest(tmp_path)
    received = {}

    def fake_upload(manifest, start_date, **kwargs):
        received.update({"manifest": manifest, "start_date": start_date, **kwargs})
        return []

    monkeypatch.setattr("ai_music_studio.cli.upload_album", fake_upload)
    assert main(["youtube", str(path), "--start-date", "2026-12-01",
                 "--days-gap", "4"]) == 0
    capsys.readouterr()
    assert received["days_gap"] == 4


def test_plan_rejects_album_without_selection(tmp_path):
    path = _manifest(tmp_path, selected="false")
    text = path.read_text(encoding="utf-8").replace("youtube: true", "youtube: false")
    path.write_text(text, encoding="utf-8")

    with pytest.raises(ConfigurationError, match="No songs"):
        plan_uploads(path, date(2026, 12, 1))


def test_json_album_discovers_release_assets(tmp_path):
    song = tmp_path / "01-first"
    (song / "output").mkdir(parents=True)
    (song / "output" / "video.mp4").write_bytes(b"video")
    (song / "output" / "First.srt").write_text("caption", encoding="utf-8")
    (song / "thumbnail.png").write_bytes(b"image")
    path = tmp_path / "album.json"
    path.write_text(json.dumps({
        "title": "Album", "language": "en",
        "tracks": [{"number": 1, "folder": "01-first", "title": "First",
                    "youtube": {"selected": True}}],
    }), encoding="utf-8")

    item = plan_uploads(path, date(2026, 12, 1))[0]

    assert item.song_id == "1"
    assert item.thumbnail == song / "thumbnail.png"
    assert item.caption == song / "output" / "First.srt"
    assert item.language == "en"
    assert item.contains_synthetic_media is True


def test_upload_restart_finishes_assets_without_duplicate_video(tmp_path):
    pytest.importorskip("googleapiclient.http")
    path = _manifest(tmp_path, selected="false")
    text = path.read_text(encoding="utf-8").replace("youtube: true", "youtube: false")
    text = text.replace("selected: false", "selected: true", 1)
    text = text.replace("  tags: [album, telugu]", "  tags: [album, telugu]\n  language: en")
    path.write_text(text, encoding="utf-8")
    (tmp_path / "one" / "thumbnail.png").write_bytes(b"image")
    (tmp_path / "one" / "output" / "First.srt").write_text("caption", encoding="utf-8")
    start = date.today() + timedelta(days=10)
    service = MagicMock()
    service.channels.return_value.list.return_value.execute.return_value = {
        "items": [{"id": "UC-test", "snippet": {"title": "Test"}}]
    }
    service.videos.return_value.insert.return_value.execute.return_value = {"id": "abc123"}
    service.videos.return_value.list.return_value.execute.return_value = {
        "items": [{"id": "abc123", "snippet": {"channelId": "UC-test"}}]
    }
    service.thumbnails.return_value.set.return_value.execute.side_effect = [RuntimeError("temporary"), {}]

    with pytest.raises(RuntimeError, match="temporary"):
        upload_album(path, start, service=service, progress=lambda _: None)
    saved = json.loads((tmp_path / "youtube_uploads.json").read_text(encoding="utf-8"))
    assert len(saved["uploads"]) == 1
    assert saved["uploads"][0]["video_id"] == "abc123"
    assert saved["uploads"][0]["channel_id"] == "UC-test"

    upload_album(path, start, service=service, progress=lambda _: None)

    assert service.videos.return_value.insert.call_count == 1
    assert service.thumbnails.return_value.set.call_count == 2
    assert service.captions.return_value.insert.call_count == 1
    body = service.videos.return_value.insert.call_args.kwargs["body"]
    assert body["status"]["containsSyntheticMedia"] is True
    assert body["snippet"]["defaultLanguage"] == "en"
    saved = json.loads((tmp_path / "youtube_uploads.json").read_text(encoding="utf-8"))
    assert saved["uploads"][0]["thumbnail_uploaded"] is True
    assert saved["uploads"][0]["caption_uploaded"] is True


def test_upload_rejects_past_schedule_before_api_call(tmp_path):
    path = _manifest(tmp_path)
    with pytest.raises(ConfigurationError, match="future"):
        upload_album(path, date(2020, 1, 1), service=MagicMock())


def test_upload_rejects_wrong_channel_before_video_insert(tmp_path):
    path = _manifest(tmp_path)
    service = MagicMock()
    service.channels.return_value.list.return_value.execute.return_value = {
        "items": [{"id": "UC-other"}]
    }

    with pytest.raises(ConfigurationError, match="expected UC-expected"):
        upload_album(
            path, date.today() + timedelta(days=10), service=service,
            expected_channel_id="UC-expected",
        )
    service.videos.return_value.insert.assert_not_called()


def test_upload_requires_expected_channel(tmp_path):
    path = _manifest(tmp_path)
    path.write_text(
        path.read_text(encoding="utf-8").replace("  channel: UC-test\n", ""),
        encoding="utf-8",
    )
    service = MagicMock()

    with pytest.raises(ConfigurationError, match="Set youtube.channel"):
        upload_album(path, date.today() + timedelta(days=10), service=service)
    service.videos.return_value.insert.assert_not_called()


def test_upload_resolves_handle_and_blocks_wrong_channel(tmp_path):
    path = _manifest(tmp_path)
    text = path.read_text(encoding="utf-8").replace("UC-test", "'@KathaRaaga'")
    path.write_text(text, encoding="utf-8")
    service = MagicMock()
    service.channels.return_value.list.return_value.execute.side_effect = [
        {"items": [{"id": "UC-other", "snippet": {"title": "Other"}}]},
        {"items": [{"id": "UC-katha", "snippet": {"title": "KathaRaaga"}}]},
    ]

    with pytest.raises(ConfigurationError, match="expected @KathaRaaga"):
        upload_album(path, date.today() + timedelta(days=10), service=service)
    service.videos.return_value.insert.assert_not_called()


def test_channel_inspection_can_reauthorize_without_upload(monkeypatch):
    service = MagicMock()
    service.channels.return_value.list.return_value.execute.side_effect = [
        {"items": [{"id": "UC-katha", "snippet": {"title": "KathaRaaga"}}]},
        {"items": [{"id": "UC-katha", "snippet": {"title": "KathaRaaga"}}]},
    ]
    auth = MagicMock(return_value=service)
    monkeypatch.setattr("ai_music_studio.youtube._youtube_service", auth)

    actual = inspect_youtube_channel(expected="@KathaRaaga", reauthorize=True)

    assert actual == {"id": "UC-katha", "title": "KathaRaaga"}
    assert auth.call_args.kwargs["reauthorize"] is True
    service.videos.return_value.insert.assert_not_called()


def test_cli_inspects_channel_without_upload(monkeypatch, capsys):
    inspection = MagicMock(return_value={"id": "UC-katha", "title": "KathaRaaga"})
    monkeypatch.setattr("ai_music_studio.cli.inspect_youtube_channel", inspection)

    assert main(["youtube-channel", "--expected", "@KathaRaaga", "--reauthorize"]) == 0

    assert json.loads(capsys.readouterr().out)["id"] == "UC-katha"
    assert inspection.call_args.kwargs["expected"] == "@KathaRaaga"
    assert inspection.call_args.kwargs["reauthorize"] is True


def test_upload_rejects_legacy_record_without_channel_id(tmp_path):
    path = _manifest(tmp_path)
    start = date.today() + timedelta(days=10)
    plan = plan_uploads(path, start)
    (tmp_path / "youtube_uploads.json").write_text(json.dumps({"uploads": [{
        "song_id": plan[0].song_id, "file": str(plan[0].video),
        "title": plan[0].title,
        "publish_at": plan[0].publish_at.isoformat().replace("+00:00", "Z"),
        "video_id": "old-video",
    }]}), encoding="utf-8")
    service = MagicMock()
    service.channels.return_value.list.return_value.execute.return_value = {
        "items": [{"id": "UC-test", "snippet": {"title": "Test"}}]
    }

    with pytest.raises(ConfigurationError, match="no verified channel ID"):
        upload_album(path, start, service=service, progress=lambda _: None)
    service.videos.return_value.insert.assert_not_called()


def _playlist_manifest(tmp_path):
    path = _manifest(tmp_path)
    text = path.read_text(encoding="utf-8")
    text = text.replace("  channel: UC-test\n", "  channel: UC-test\n"
                        "  playlist:\n    title: Rain Songs\n"
                        "    description: Test playlist\n    privacy_status: private\n")
    text = text.replace("    youtube: true", "    youtube: false")
    path.write_text(text, encoding="utf-8")
    return path


def test_upload_creates_playlist_and_adds_video_once(tmp_path):
    pytest.importorskip("googleapiclient.http")
    path = _playlist_manifest(tmp_path)
    service = MagicMock()
    service.channels.return_value.list.return_value.execute.return_value = {
        "items": [{"id": "UC-test", "snippet": {"title": "Test"}}]
    }
    service.playlists.return_value.insert.return_value.execute.return_value = {"id": "PL-test"}
    service.playlists.return_value.list.return_value.execute.return_value = {
        "items": [{"snippet": {"channelId": "UC-test"}}]
    }
    service.playlistItems.return_value.list.return_value.execute.return_value = {"items": []}
    service.videos.return_value.insert.return_value.execute.return_value = {"id": "vid-test"}
    service.videos.return_value.list.return_value.execute.return_value = {
        "items": [{"id": "vid-test", "snippet": {"channelId": "UC-test"}}]
    }
    start = date.today() + timedelta(days=10)

    upload_album(path, start, service=service, progress=lambda _: None)
    upload_album(path, start, service=service, progress=lambda _: None)

    assert service.playlists.return_value.insert.call_count == 1
    assert service.videos.return_value.insert.call_count == 1
    assert service.playlistItems.return_value.insert.call_count == 1
    body = service.playlistItems.return_value.insert.call_args.kwargs["body"]
    assert body["snippet"]["resourceId"]["videoId"] == "vid-test"
    state = json.loads((tmp_path / "youtube_uploads.json").read_text(encoding="utf-8"))
    assert state["playlist"]["id"] == "PL-test"
    assert state["uploads"][0]["playlist_id"] == "PL-test"


def test_existing_video_is_added_to_new_playlist_without_reupload(tmp_path):
    pytest.importorskip("googleapiclient.http")
    path = _playlist_manifest(tmp_path)
    start = date.today() + timedelta(days=10)
    item = plan_uploads(path, start)[0]
    (tmp_path / "youtube_uploads.json").write_text(json.dumps({"uploads": [{
        "song_id": item.song_id, "video_id": "vid-existing", "channel_id": "UC-test",
        "file": str(item.video), "title": item.title,
        "publish_at": item.publish_at.isoformat().replace("+00:00", "Z"),
    }]}), encoding="utf-8")
    service = MagicMock()
    service.channels.return_value.list.return_value.execute.return_value = {
        "items": [{"id": "UC-test", "snippet": {"title": "Test"}}]
    }
    service.playlists.return_value.insert.return_value.execute.return_value = {"id": "PL-new"}
    service.videos.return_value.list.return_value.execute.return_value = {
        "items": [{"id": "vid-existing", "snippet": {"channelId": "UC-test"}}]
    }
    service.playlistItems.return_value.list.return_value.execute.return_value = {"items": []}

    upload_album(path, start, service=service, progress=lambda _: None)

    service.videos.return_value.insert.assert_not_called()
    assert service.playlistItems.return_value.insert.call_count == 1
    state = json.loads((tmp_path / "youtube_uploads.json").read_text(encoding="utf-8"))
    assert state["uploads"][0]["playlist_id"] == "PL-new"


def test_deleted_video_is_reuploaded_into_saved_playlist(tmp_path):
    pytest.importorskip("googleapiclient.http")
    path = _playlist_manifest(tmp_path)
    start = date.today() + timedelta(days=10)
    item = plan_uploads(path, start)[0]
    old = {
        "song_id": item.song_id, "video_id": "vid-deleted", "channel_id": "UC-test",
        "file": str(item.video), "title": item.title,
        "publish_at": item.publish_at.isoformat().replace("+00:00", "Z"),
    }
    playlist = {
        "id": "PL-existing", "channel_id": "UC-test", "title": "Rain Songs",
        "description": "Test playlist", "privacy_status": "private",
    }
    (tmp_path / "youtube_uploads.json").write_text(
        json.dumps({"uploads": [old], "playlist": playlist}), encoding="utf-8"
    )
    service = MagicMock()
    service.channels.return_value.list.return_value.execute.return_value = {
        "items": [{"id": "UC-test", "snippet": {"title": "Test"}}]
    }
    service.videos.return_value.list.return_value.execute.return_value = {"items": []}
    service.videos.return_value.insert.return_value.execute.return_value = {"id": "vid-new"}
    service.playlists.return_value.list.return_value.execute.return_value = {
        "items": [{"snippet": {"channelId": "UC-test"}}]
    }
    service.playlistItems.return_value.list.return_value.execute.return_value = {"items": []}

    upload_album(path, start, service=service, progress=lambda _: None)

    service.playlists.return_value.insert.assert_not_called()
    assert service.videos.return_value.insert.call_count == 1
    body = service.playlistItems.return_value.insert.call_args.kwargs["body"]
    assert body["snippet"]["resourceId"]["videoId"] == "vid-new"
    state = json.loads((tmp_path / "youtube_uploads.json").read_text(encoding="utf-8"))
    assert state["uploads"][0]["video_id"] == "vid-new"
    assert state["uploads"][0]["playlist_id"] == "PL-existing"
    assert state["removed_uploads"][0]["video_id"] == "vid-deleted"


def test_only_video_not_found_error_counts_as_deleted():
    from googleapiclient.errors import HttpError
    from httplib2 import Response

    missing = HttpError(
        Response({"status": "404"}),
        b'{"error":{"errors":[{"reason":"videoNotFound"}]}}',
    )
    playlist_missing = HttpError(
        Response({"status": "404"}),
        b'{"error":{"errors":[{"reason":"playlistNotFound"}]}}',
    )

    assert _is_missing_video_error(missing)
    assert not _is_missing_video_error(playlist_missing)
