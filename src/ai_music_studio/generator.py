from __future__ import annotations

import shutil
import time
import uuid
from dataclasses import asdict
from pathlib import Path
from typing import Any

from .audio_validation import validate_audio
from .client import AceStepClient, sanitize
from .config import Settings, SongConfig
from .downloader import atomic_copy_audio, find_audio_files
from .exceptions import GenerationError
from .metadata import atomic_json, safe_slug, utc_now


class SongGenerator:
    def __init__(self, settings: Settings, client: AceStepClient | None = None):
        self.settings = settings
        self.client = client or AceStepClient(settings)

    def generate(
        self,
        song: SongConfig,
        output_dir: Path | None = None,
        overwrite: bool = False,
        base_name: str = "variation",
        consolidated_record: bool = False,
        record_dir: Path | None = None,
    ) -> list[Path]:
        song.validate()
        target = output_dir or self.settings.output_dir / safe_slug(song.title)
        target.mkdir(parents=True, exist_ok=True)
        extension = song.audio_format.replace("wav32", "wav")
        expected = [
            target / (f"{base_name}.{extension}" if song.variations == 1 else f"{base_name}_{i:02d}.{extension}")
            for i in range(1, song.variations + 1)
        ]
        if not overwrite and any(p.exists() for p in expected):
            raise GenerationError(f"Output exists; use --force to overwrite: {target}")
        request_id, started = str(uuid.uuid4()), time.monotonic()
        state_path = (record_dir or target) / (
            "generation.json" if consolidated_record else "generation_state.json"
        )
        state: dict[str, Any] = {"request_id": request_id, "state": "running", "started_at": utc_now(), "title": song.title}
        atomic_json(state_path, state)
        temporary_dir: str | None = None
        try:
            result = self.client.generate(song)
            if isinstance(result, dict):
                temporary_dir = result.get("temporary_dir")
            if not consolidated_record:
                self.client.save_diagnostic(result, target / f"{request_id}.response.json")
            sources = list(dict.fromkeys(find_audio_files(result)))
            if len(sources) < song.variations:
                raise GenerationError(f"Expected {song.variations} audio file(s), found {len(sources)}")
            outputs: list[Path] = []
            result_outputs = result.get("outputs", []) if isinstance(result, dict) else []
            first_output = result_outputs[0] if result_outputs else {}
            server_seed = first_output.get("seed_value") if isinstance(first_output, dict) else None
            details = first_output.get("generation_info") if isinstance(first_output, dict) else None
            generation_records: list[dict[str, Any]] = []
            for index, (source, destination) in enumerate(zip(sources, expected), 1):
                actual_destination = destination.with_suffix(source.suffix.lower())
                atomic_copy_audio(source, actual_destination)
                quality = validate_audio(actual_destination, song.duration)
                metadata = {
                    "schema_version": 1, "request_id": request_id, "variation": index,
                    "generated_at": utc_now(), "generation_seconds": round(time.monotonic() - started, 3),
                    "requested": asdict(song), "server": {"seed": server_seed, "details": details},
                    "model": {"ace_step_version": "unknown", "audio_checkpoint": "unknown", "language_model_checkpoint": "unknown", "revision": "unknown"},
                    "endpoint": self.settings.url, "audio": quality,
                }
                if consolidated_record:
                    generation_records.append(metadata)
                else:
                    atomic_json(actual_destination.with_suffix(".quality.json"), quality)
                    atomic_json(actual_destination.with_suffix(".metadata.json"), metadata)
                outputs.append(actual_destination)
            state.update({
                "state": "completed",
                "completed_at": utc_now(),
                "outputs": [p.name for p in outputs],
            })
            if consolidated_record:
                state["generations"] = generation_records
                state["raw_response"] = sanitize(result)
            atomic_json(state_path, state)
            return outputs
        except KeyboardInterrupt:
            state.update({"state": "interrupted", "updated_at": utc_now()})
            atomic_json(state_path, state)
            raise
        except Exception as exc:
            state_name = "unknown" if "unknown" in str(exc).lower() else "failed"
            state.update({"state": state_name, "updated_at": utc_now(), "error": f"{type(exc).__name__}: {exc}"})
            atomic_json(state_path, state)
            raise
        finally:
            if temporary_dir:
                shutil.rmtree(temporary_dir, ignore_errors=True)

