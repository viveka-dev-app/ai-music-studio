from __future__ import annotations

import json
import logging
import tempfile
import time
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urljoin, urlparse

import requests

from .config import Settings, SongConfig
from .exceptions import AmbiguousGenerationError, APIConnectionError, GenerationError

LOG = logging.getLogger(__name__)
OMITTED_INDICES = {20, 48}

# Exact values from the successful local generation. User-facing fields are overwritten below.
PROVEN_PARAMETERS: dict[int, Any] = {
    0: "", 1: "", 2: 76, 3: "", 4: "4", 5: "te", 6: 8, 7: 7.0, 8: True,
    9: "-1", 10: None, 11: 240, 12: 1, 13: None, 14: "", 15: 0.0, 16: -1,
    17: "Fill the audio semantic mask based on the given conditions:", 18: 1.0, 19: 0.0,
    21: False, 22: False, 23: 0.0, 24: 1.0, 25: 3.0, 26: "ode", 27: "euler",
    28: 0.0, 29: 0.0, 30: True, 31: "double", 32: 0.02, 33: 0.06, 34: "haar",
    35: "", 36: "mp3", 37: "192k", 38: 48000, 39: 0.85, 40: True, 41: 2.0,
    42: 0, 43: 0.9, 44: "NO USER INPUT", 45: True, 46: False, 47: True,
    49: False, 50: True, 51: False, 52: False, 53: 0.5, 54: 8, 55: "vocals",
    56: [], 57: True, 58: -1.0, 59: 0.0, 60: 0.0, 61: 0.0, 62: 1.0,
    63: "balanced", 64: 0.5, 65: 0.0, 66: "", 67: False, 68: "", 69: "",
    70: 0.0, 71: 1.0, 72: 1, 73: False,
}


def build_generation_args(song: SongConfig) -> list[Any]:
    song.validate()
    p = dict(PROVEN_PARAMETERS)
    p.update({
        0: song.style, 1: "" if song.instrumental else song.lyrics, 2: song.bpm,
        3: song.musical_key, 4: song.time_signature, 5: song.language,
        6: song.inference_steps, 7: song.guidance_scale, 8: song.seed is None,
        9: "-1" if song.seed is None else str(song.seed), 11: song.duration,
        12: song.variations, 36: song.audio_format, 37: song.mp3_bitrate,
        38: song.sample_rate, 40: song.normalize, 55: "vocals" if not song.instrumental else "strings",
    })
    return [p[i] for i in range(74) if i not in OMITTED_INDICES]


def sanitize(value: Any) -> Any:
    if isinstance(value, Path):
        return value.name
    if isinstance(value, dict):
        return {str(k): sanitize(v) for k, v in value.items() if str(k).lower() not in {"token", "password", "api_key"}}
    if isinstance(value, (list, tuple)):
        return [sanitize(v) for v in value]
    if isinstance(value, str) and ("AppData" in value or "/tmp/" in value):
        return Path(value).name
    return value


class AceStepClient:
    def __init__(self, settings: Settings, client_factory: Any = None):
        self.settings = settings
        self._factory = client_factory
        self._client: Any = None

    def connect(self) -> Any:
        if self._client is not None:
            return self._client
        factory = self._factory or requests.Session
        if self.settings.username:
            auth = (self.settings.username, self.settings.password)
        else:
            auth = None
        session = factory()
        if auth is not None:
            session.auth = auth
        if self.settings.api_key:
            session.headers["Authorization"] = f"Bearer {self.settings.api_key}"
        self._client = session
        return session

    def _url(self, path: str) -> str:
        if path.startswith(("http://", "https://")):
            return path
        return urljoin(self.settings.url.rstrip("/") + "/", path.lstrip("/"))

    def _request(self, method: str, path: str, *, retry: bool = True, **kwargs: Any) -> requests.Response:
        session = self.connect()
        attempts = self.settings.retries if retry else 1
        last: Exception | None = None
        for attempt in range(attempts):
            try:
                response = session.request(method, self._url(path), **kwargs)
                response.raise_for_status()
                return response
            except (requests.Timeout, requests.ConnectionError) as exc:
                last = exc
                if attempt + 1 < attempts:
                    time.sleep(2**attempt)
            except requests.RequestException as exc:
                raise APIConnectionError(f"ACE-Step request failed: {exc}") from exc
        raise APIConnectionError(f"Unable to reach ACE-Step endpoint: {last}")

    @staticmethod
    def _unwrap(response: requests.Response) -> Any:
        try:
            body = response.json()
        except ValueError as exc:
            raise GenerationError("ACE-Step returned invalid JSON") from exc
        if isinstance(body, dict) and (body.get("error") or body.get("code", 200) != 200):
            raise GenerationError(f"ACE-Step API error: {body.get('error') or body.get('code')}")
        return body

    def inspect_api(self) -> Any:
        health = self._unwrap(self._request("GET", "/health", timeout=self.settings.connect_timeout))
        models = self._unwrap(self._request("GET", "/v1/models", timeout=self.settings.connect_timeout))
        return {"health": health, "models": models}

    def generate(self, song: SongConfig) -> Any:
        song.validate()
        payload = {
            "caption": song.style,
            "lyrics": "" if song.instrumental else song.lyrics,
            "duration": song.duration,
            "bpm": song.bpm,
            "key_scale": song.musical_key,
            "time_signature": song.time_signature,
            "vocal_language": song.language,
            "inference_steps": song.inference_steps,
            "guidance_scale": song.guidance_scale,
            "use_random_seed": song.seed is None,
            "seed": -1 if song.seed is None else song.seed,
            "batch_size": song.variations,
            "audio_format": song.audio_format,
            "thinking": False,
            "use_cot_caption": True,
            "use_cot_language": True,
        }
        try:
            response = self._request(
                "POST", "/release_task", retry=False, json=payload,
                timeout=self.settings.connect_timeout,
            )
            submitted = self._unwrap(response)
        except (APIConnectionError, requests.Timeout, requests.ConnectionError) as exc:
            raise AmbiguousGenerationError(f"Generation outcome unknown after connection loss: {exc}") from exc

        data = submitted.get("data", submitted) if isinstance(submitted, dict) else submitted
        task_id = data.get("task_id") if isinstance(data, dict) else None
        if not task_id:
            raise GenerationError(f"No task_id in release_task response: {sanitize(submitted)!r}")

        deadline = time.monotonic() + self.settings.generation_timeout
        record: dict[str, Any] = {}
        while time.monotonic() < deadline:
            queried = self._unwrap(self._request(
                "POST", "/query_result", json={"task_id_list": [str(task_id)]},
                timeout=self.settings.connect_timeout,
            ))
            records = queried.get("data", []) if isinstance(queried, dict) else []
            if isinstance(records, dict):
                records = [records]
            record = next(
                (item for item in records if str(item.get("task_id")) == str(task_id)), {}
            )
            try:
                status = int(record.get("status", 0))
            except (TypeError, ValueError):
                raise GenerationError(f"Invalid task status: {record.get('status')!r}")
            if status == 2:
                raise GenerationError(f"ACE-Step generation failed: {record.get('result') or record}")
            if status == 1:
                break
            time.sleep(5)
        else:
            raise AmbiguousGenerationError(
                f"Task {task_id} did not complete within {self.settings.generation_timeout}s"
            )

        outputs = record.get("result", [])
        if isinstance(outputs, str):
            try:
                outputs = json.loads(outputs or "[]")
            except json.JSONDecodeError as exc:
                raise GenerationError("ACE-Step task result contains invalid JSON") from exc
        if not isinstance(outputs, list) or not outputs:
            raise GenerationError("ACE-Step succeeded but returned no audio files")

        temp_dir = Path(tempfile.mkdtemp(prefix="ai-music-studio-"))
        local_files: list[str] = []
        try:
            for index, output in enumerate(outputs, 1):
                file_url = output.get("file") or output.get("url") if isinstance(output, dict) else None
                if not file_url:
                    continue
                parsed = urlparse(str(file_url))
                source_path = parse_qs(parsed.query).get("path", [parsed.path])[0]
                suffix = Path(source_path).suffix or f".{song.audio_format.replace('wav32', 'wav')}"
                destination = temp_dir / f"variation-{index}{suffix}"
                audio = self._request("GET", str(file_url), timeout=300)
                destination.write_bytes(audio.content)
                local_files.append(str(destination))
        except Exception:
            import shutil
            shutil.rmtree(temp_dir, ignore_errors=True)
            raise
        if not local_files:
            import shutil
            shutil.rmtree(temp_dir, ignore_errors=True)
            raise GenerationError("ACE-Step result did not contain downloadable audio URLs")
        return {
            "task_id": str(task_id), "status": 1, "outputs": outputs,
            "local_files": local_files, "temporary_dir": str(temp_dir),
        }

    @staticmethod
    def save_diagnostic(result: Any, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(sanitize(result), ensure_ascii=False, indent=2, default=str), encoding="utf-8")

