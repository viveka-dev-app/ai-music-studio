
import json
import shutil
from urllib.parse import urlparse

import pytest

from ai_music_studio.client import AceStepClient, build_generation_args
from ai_music_studio.config import Settings, SongConfig
from ai_music_studio.exceptions import AmbiguousGenerationError


def settings(tmp_path):
    return Settings("https://example.test", None, None, None, tmp_path, "mp3", "192k", 48000, 240)


def test_proven_argument_mapping_and_type():
    args = build_generation_args(SongConfig("T", "te", "L", "S", sample_rate=48000))
    assert len(args) == 72
    assert args[0:6] == ["S", "L", 76, "", "4", "te"]
    assert args[37] == 48000  # original index 38 after omitted index 20
    assert type(args[37]) is int


def test_ambiguous_timeout_not_retried(tmp_path):
    import requests

    class FakeSession:
        def __init__(self):
            self.headers = {}

        def request(self, *args, **kwargs):
            raise requests.Timeout("late")

    client = AceStepClient(settings(tmp_path), FakeSession)
    with pytest.raises(AmbiguousGenerationError):
        client.generate(SongConfig("T", "te", "L", "S"))


def test_rest_generation_polls_numeric_status_and_downloads(tmp_path, monkeypatch):
    monkeypatch.setattr("ai_music_studio.client.time.sleep", lambda _: None)

    class Response:
        def __init__(self, body=None, content=b""):
            self._body = body
            self.content = content

        def raise_for_status(self):
            return None

        def json(self):
            return self._body

    class FakeSession:
        def __init__(self):
            self.headers = {}
            self.polls = 0

        def request(self, method, url, **kwargs):
            path = urlparse(url).path
            if path == "/release_task":
                assert kwargs["json"]["batch_size"] == 1
                return Response({"data": {"task_id": "task-1"}, "code": 200})
            if path == "/query_result":
                self.polls += 1
                status = 0 if self.polls == 1 else 1
                task_result = json.dumps([{"file": "/v1/audio?path=%2Ftmp%2Fx.mp3"}])
                data = [{"task_id": "task-1", "status": status, "result": task_result}]
                return Response({"data": data, "code": 200})
            if path == "/v1/audio":
                return Response(content=b"ID3" + b"x" * 200)
            raise AssertionError(path)

    client = AceStepClient(settings(tmp_path), FakeSession)
    result = client.generate(SongConfig("T", "te", "L", "S", variations=1))
    try:
        assert result["status"] == 1
        assert len(result["local_files"]) == 1
    finally:
        shutil.rmtree(result["temporary_dir"], ignore_errors=True)

