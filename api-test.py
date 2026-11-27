"""ACE-Step 1.5 REST API smoke test."""

from __future__ import annotations

import json
import os
import time
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urljoin, urlparse

import requests


def load_dotenv(path: Path = Path(".env")) -> None:
    if not path.exists():
        return
    for raw_line in path.read_text(encoding="utf-8-sig").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def find_value(value: Any, keys: set[str]) -> Any | None:
    """Find a response field across differently wrapped template versions."""
    if isinstance(value, dict):
        for key, child in value.items():
            if key.lower() in keys and child not in (None, ""):
                return child
        for child in value.values():
            found = find_value(child, keys)
            if found is not None:
                return found
    elif isinstance(value, list):
        for child in value:
            found = find_value(child, keys)
            if found is not None:
                return found
    return None


def api_url(base_url: str, path: str) -> str:
    return urljoin(base_url.rstrip("/") + "/", path.lstrip("/"))


def task_record(response: Any, task_id: str) -> dict[str, Any]:
    """Return this task's record from the API response wrapper."""
    records = response.get("data", []) if isinstance(response, dict) else []
    if isinstance(records, dict):
        records = [records]
    for record in records:
        if isinstance(record, dict) and str(record.get("task_id")) == task_id:
            return record
    return {}


def parse_outputs(record: dict[str, Any]) -> list[dict[str, Any]]:
    """The API encodes the generated-file list as JSON inside `result`."""
    value = record.get("result", [])
    if isinstance(value, str):
        value = json.loads(value or "[]")
    if not isinstance(value, list):
        raise RuntimeError(f"Unexpected task result: {value!r}")
    return [item for item in value if isinstance(item, dict)]


def main() -> None:
    load_dotenv()
    base_url = os.getenv("ACE_STEP_URL", "https://n5gzcktfbsxsnv-8000.proxy.runpod.net/").strip()
    if not base_url:
        raise RuntimeError("Set ACE_STEP_URL in .env, e.g. https://<POD_ID>-8000.proxy.runpod.net")

    session = requests.Session()

    health = session.get(api_url(base_url, "/health"), timeout=30)
    health.raise_for_status()
    print("Health:", health.text)

    payload = {
        "caption": "Upbeat indie pop with jangly guitars and energetic vocals",
        "lyrics": (
            "[Verse 1]\nWalking down the street\nMusic in my feet\n\n"
            "[Chorus]\nWe are alive tonight"
        ),
        "duration": 60,
    }
    response = session.post(api_url(base_url, "/release_task"), json=payload, timeout=60)
    response.raise_for_status()
    submitted = response.json()
    task_id = find_value(submitted, {"task_id", "taskid", "id"})
    if not task_id:
        raise RuntimeError(f"No task_id in release_task response: {submitted!r}")
    print(f"Submitted task: {task_id}")

    result: Any = None
    deadline = time.monotonic() + int(os.getenv("ACE_STEP_GENERATION_TIMEOUT", "900"))
    while time.monotonic() < deadline:
        response = session.post(
            api_url(base_url, "/query_result"),
            json={"task_id_list": [str(task_id)]},
            timeout=60,
        )
        response.raise_for_status()
        result = response.json()
        record = task_record(result, str(task_id))
        try:
            status = int(record.get("status", 0))
        except (TypeError, ValueError):
            status = record.get("status")
        status_name = {0: "processing", 1: "succeeded", 2: "failed"}.get(
            status, f"unknown ({status!r})"
        )
        print(f"Status: {status_name}")

        if status == 2:
            raise RuntimeError(f"Generation failed: {json.dumps(result, indent=2)}")
        if status == 1:
            break
        time.sleep(5)
    else:
        raise TimeoutError(f"Task {task_id} did not finish before the timeout")

    outputs = parse_outputs(task_record(result, str(task_id)))
    file_urls = [item.get("file") or item.get("url") for item in outputs]
    file_urls = [str(url) for url in file_urls if url]
    if not file_urls:
        raise RuntimeError(f"Succeeded response has no audio files: {result!r}")

    for index, file_url in enumerate(file_urls, start=1):
        download_url = urljoin(base_url.rstrip("/") + "/", file_url)
        audio = session.get(download_url, timeout=300)
        audio.raise_for_status()

        parsed_url = urlparse(download_url)
        source_path = parse_qs(parsed_url.query).get("path", [parsed_url.path])[0]
        suffix = Path(source_path).suffix or ".mp3"
        output_path = Path(f"generated-song-{index}{suffix}")
        output_path.write_bytes(audio.content)
        print(f"Saved: {output_path.resolve()}")


if __name__ == "__main__":
    main()
