"""Plan and render a 24-frame music-video story from a song directory."""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
import os
import re
import sys
import wave
from datetime import UTC, datetime
from itertools import pairwise
from pathlib import Path

import requests

from .media import existing_media, media_path

COUNT = 24
IMAGE_URL = "https://api.openai.com/v1/images/generations"
TEXT_URL = "https://api.openai.com/v1/responses"


def write_json(path: Path, data: dict) -> None:
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def song_inputs(song: Path) -> dict:
    lyrics = (song / "lyrics.txt").read_text(encoding="utf-8-sig")
    audio = existing_media(song / "approved.wav")
    if not audio.exists():
        candidates = (sorted((song / "output").glob("*.wav"))
                      + sorted(media_path(song / "output").glob("*.wav"))
                      + sorted(song.glob("*.wav")))
        if len(candidates) != 1:
            raise ValueError("Expected exactly one WAV in the song folder or output folder")
        audio = candidates[0]
    with wave.open(str(audio), "rb") as stream:
        duration = stream.getnframes() / stream.getframerate()
    lrc_files = sorted((song / "output").glob("*.lrc"))
    lrc = lrc_files[0].read_text(encoding="utf-8-sig") if len(lrc_files) == 1 else ""
    timed = [{"seconds": int(m[1]) * 60 + float(m[2]), "text": m[3]}
             for m in re.finditer(r"\[(\d+):(\d+(?:\.\d+)?)\](.+)", lrc)]
    context = {}
    for name in ("creative.json", "generation.json", "metadata.json",
                 "style.txt", "production_notes.md"):
        path = song / name
        if not path.exists() and name == "generation.json":
            path = song / "output" / name
        if path.exists():
            value = path.read_text(encoding="utf-8-sig")
            context[name] = json.loads(value) if name.endswith(".json") else value
    return {"lyrics": lyrics, "audio": audio, "duration": duration,
            "timed_lyrics": timed, "creative_context": context}


def _key() -> str:
    key = os.environ.get("OPENAI_API_KEY")
    if not key:
        raise ValueError("OPENAI_API_KEY is required for API planning or generation")
    return key


def _post(url: str, payload: dict, timeout: int = 180) -> dict:
    response = requests.post(url, json=payload,
                             headers={"Authorization": f"Bearer {_key()}"}, timeout=timeout)
    if not response.ok:
        raise RuntimeError(f"Provider request failed (HTTP {response.status_code})")
    return response.json()


def plan(song: Path, model: str, *, planning_budget: float, planning_estimate: float) -> None:
    """Use a text model for new songs; cost ceiling is caller supplied."""
    if planning_budget <= 0 or planning_estimate <= 0 or planning_estimate > planning_budget:
        raise ValueError("Set a positive --planning-estimate within --planning-budget")
    data = song_inputs(song)
    prompt = (
        "Act as a Telugu/English music-video director. Analyze the complete lyrics, "
        "including implied emotion, relationships and cultural context. Return ONLY a JSON "
        "object with keys concept (object) and scenes (array of exactly 24 objects). "
        "Concept needs language, theme, central_narrative, narrator, emotion_arc, characters, "
        "environments, visual_style, palette, motifs, beginning, development, climax, resolution. "
        "Each scene needs section, lyric_anchor, narrative_purpose, emotion, characters, "
        "environment, framing, lighting_palette, image_prompt, camera_movement, "
        "start_seconds, end_seconds. Use timed lyrics when available; no invented major events. "
        "Start at zero, end at exact audio duration, cover time continuously, use varied framing. "
        "Images are photorealistic 16:9 with no text or watermarks. "
        "Every recurrent character needs a stable detailed identity in every relevant prompt.\n"
        f"Duration: {data['duration']:.3f} seconds\nLyrics:\n{data['lyrics']}\n"
        f"Timed lyrics: {json.dumps(data['timed_lyrics'], ensure_ascii=False)}\n"
        f"Other song context: {json.dumps(data['creative_context'], ensure_ascii=False)}"
    )
    result = _post(TEXT_URL, {"model": model, "input": prompt,
                              "text": {"format": {"type": "json_object"}}})
    manifest_path = song / "generation-manifest.json"
    manifest = read_json(manifest_path) if manifest_path.exists() else {"scenes": {}, "estimated_spend_usd": 0.0}
    manifest["planning"] = {"provider": "openai", "model": model,
                            "usage": result.get("usage"),
                            "estimated_cost_usd": planning_estimate}
    write_json(manifest_path, manifest)
    content = "".join(part.get("text", "") for item in result.get("output", [])
                      for part in item.get("content", []) if part.get("type") == "output_text")
    planned = json.loads(content)
    scenes = planned["scenes"]
    if len(scenes) != COUNT:
        raise ValueError(f"Planner returned {len(scenes)} scenes, expected 24; no files changed")
    for i, scene in enumerate(scenes, 1):
        scene["number"] = i
        if not 0 <= scene["start_seconds"] < scene["end_seconds"] <= data["duration"] + .1:
            raise ValueError(f"Invalid timing in scene {i}")
    if abs(scenes[0]["start_seconds"]) > .1 or abs(scenes[-1]["end_seconds"] - data["duration"]) > .1:
        raise ValueError("Storyboard must span the entire WAV")
    if any(abs(a["end_seconds"] - b["start_seconds"]) > .1
           for a, b in pairwise(scenes)):
        raise ValueError("Storyboard timing must be continuous")
    write_json(song / "visual-concept.json", planned["concept"])
    write_json(song / "storyboard.json", {"audio": str(data["audio"].relative_to(media_path(song))
                                                  if data["audio"].is_relative_to(media_path(song))
                                                  else data["audio"].relative_to(song)),
                                         "duration_seconds": data["duration"],
                                         "timing_source": "LRC and director estimate" if data["timed_lyrics"] else "director estimate",
                                         "scenes": scenes})


def _pillow():
    try:
        from PIL import Image, ImageDraw, ImageOps
    except ImportError as exc:
        raise ValueError("Install Pillow to validate images and create contact sheets") from exc
    return Image, ImageDraw, ImageOps


def inspect_image(path: Path) -> dict:
    Image, _, _ = _pillow()
    issues = []
    try:
        with Image.open(path) as image:
            image.verify()
        with Image.open(path) as image:
            width, height = image.size
            if abs(width / height - 16 / 9) > .015:
                issues.append("aspect ratio differs from 16:9")
            if width < 1280 or height < 720:
                issues.append("resolution below 1280x720")
    except (OSError, ValueError) as exc:
        return {"file": str(path), "passed": False, "issues": [f"Unreadable image: {exc}"]}
    return {"file": str(path), "passed": not issues, "issues": issues,
            "size": [width, height], "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}


def review(song: Path) -> dict:
    rows, hashes = [], {}
    for i in range(1, COUNT + 1):
        path = existing_media(song / "images" / f"scene-{i:02}.png")
        row = inspect_image(path) if path.exists() else {"file": str(path), "passed": False,
                                                        "issues": ["missing"]}
        if row.get("sha256"):
            if row["sha256"] in hashes:
                row["issues"].append(f"exact duplicate of scene {hashes[row['sha256']]:02}")
                row["passed"] = False
            hashes[row["sha256"]] = i
        row["scene"] = i
        rows.append(row)
    report = {"checked_at": datetime.now(UTC).isoformat(), "scenes": rows,
              "passed": sum(r["passed"] for r in rows),
              "manual_review_required": ["lyric and emotional fit", "character continuity",
                                         "anatomy and artifacts", "unwanted text or watermark",
                                         "composition and repetition"]}
    write_json(song / "quality-report.json", report)
    if not any(row.get("size") for row in rows):
        return report
    Image, ImageDraw, ImageOps = _pillow()
    sheet = Image.new("RGB", (4 * 400, 6 * 255), "#161a22")
    draw = ImageDraw.Draw(sheet)
    for i, row in enumerate(rows):
        path = existing_media(song / "images" / f"scene-{i+1:02}.png")
        if path.exists() and row.get("size"):
            with Image.open(path) as original:
                thumb = ImageOps.fit(original.convert("RGB"), (384, 216))
                x, y = (i % 4) * 400 + 8, (i // 4) * 255 + 8
                sheet.paste(thumb, (x, y))
                draw.text((x, y + 220), f"{i+1:02}  {'OK' if row['passed'] else 'CHECK'}", fill="white")
    contact_sheet = media_path(song / "contact-sheet.jpg")
    contact_sheet.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(contact_sheet, quality=90)
    return report


def generate(song: Path, *, model: str, quality: str, size: str,
             unit_estimate: float, budget: float, retries: int, scene_number: int | None,
             provider_url: str = IMAGE_URL) -> None:
    if unit_estimate <= 0 or budget <= 0:
        raise ValueError("Set positive --unit-estimate and --budget values before paid calls")
    if retries < 0:
        raise ValueError("--retries cannot be negative")
    if not provider_url.startswith("https://"):
        raise ValueError("Image provider URL must use HTTPS")
    board = read_json(song / "storyboard.json")
    concept = read_json(song / "visual-concept.json")
    scenes = board["scenes"]
    if len(scenes) != COUNT:
        raise ValueError("Storyboard must contain exactly 24 scenes")
    if scene_number is not None and not 1 <= scene_number <= COUNT:
        raise ValueError("--scene must be in 1..24")
    selected = [scenes[scene_number - 1]] if scene_number else scenes
    images = media_path(song / "images")
    images.mkdir(parents=True, exist_ok=True)
    manifest_path = song / "generation-manifest.json"
    manifest = read_json(manifest_path) if manifest_path.exists() else {"scenes": {}, "estimated_spend_usd": 0.0}
    pending = [s for s in selected if not (images / f"scene-{s['number']:02}.png").exists()
               or not inspect_image(images / f"scene-{s['number']:02}.png")["passed"]]
    remaining = budget - manifest["estimated_spend_usd"]
    estimate = len(pending) * (retries + 1) * unit_estimate
    if estimate > remaining + 1e-9:
        raise ValueError(f"Estimated batch ${estimate:.2f} exceeds remaining budget ${remaining:.2f}")
    if pending:
        _key()
    print(f"Generating {len(pending)} images; worst-case estimate ${estimate:.2f}; budget ${budget:.2f}")
    manifest["provider"] = provider_url
    for scene in pending:
        i = scene["number"]
        path = images / f"scene-{i:02}.png"
        prompt = (f"Visual bible: {json.dumps(concept, ensure_ascii=False)}\n"
                  f"Scene {i}: {scene['image_prompt']}\n"
                  "One cinematic still, landscape 16:9, natural anatomy, no text, captions, logos or watermarks.")
        entry = {"status": "failed", "model": model, "quality": quality, "size": size,
                 "prompt": prompt, "attempts": 0, "estimated_cost_usd": 0.0}
        for attempt in range(retries + 1):
            if manifest["estimated_spend_usd"] + unit_estimate > budget + 1e-9:
                break
            entry["attempts"] += 1
            # Count every submitted request, including failed ones, conservatively.
            manifest["estimated_spend_usd"] += unit_estimate
            entry["estimated_cost_usd"] += unit_estimate
            manifest["scenes"][str(i)] = entry
            write_json(manifest_path, manifest)
            try:
                response = _post(provider_url, {"model": model, "prompt": prompt, "n": 1,
                                             "size": size, "quality": quality,
                                             "output_format": "png"}, timeout=300)
                raw = base64.b64decode(response["data"][0]["b64_json"])
                temp = path.with_suffix(".tmp")
                temp.write_bytes(raw)
                result = inspect_image(temp)
                if not result["passed"]:
                    temp.unlink(missing_ok=True)
                    entry["issues"] = result["issues"]
                    continue
                temp.replace(path)
                entry.update(status="generated", usage=response.get("usage"),
                             sha256=result["sha256"])
                break
            except (RuntimeError, KeyError, ValueError, requests.RequestException) as exc:
                entry["error"] = str(exc)
            finally:
                write_json(manifest_path, manifest)
        print(f"scene {i:02}: {entry['status']}")
    report = review(song)
    manifest["image_count"] = sum((images / f"scene-{i:02}.png").exists()
                                  for i in range(1, COUNT + 1))
    manifest["status"] = "generated; manual review required" if report["passed"] == COUNT else "incomplete"
    write_json(manifest_path, manifest)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["plan", "generate", "review"])
    parser.add_argument("song_dir", type=Path)
    parser.add_argument("--model", default=None)
    parser.add_argument("--provider-url", default=IMAGE_URL,
                        help="HTTPS OpenAI Images API compatible endpoint")
    parser.add_argument("--quality", default="high")
    parser.add_argument("--size", default="1536x864")
    parser.add_argument("--unit-estimate", type=float, default=0)
    parser.add_argument("--budget", type=float, default=0)
    parser.add_argument("--planning-estimate", type=float, default=0)
    parser.add_argument("--planning-budget", type=float, default=0)
    parser.add_argument("--retries", type=int, default=0)
    parser.add_argument("--scene", type=int)
    parser.add_argument("--execute", action="store_true", help="Explicitly allow paid API calls")
    args = parser.parse_args(argv)
    try:
        song = args.song_dir.resolve()
        if args.command in {"plan", "generate"} and not args.execute:
            raise ValueError("Paid API calls require --execute")
        if args.command == "plan":
            plan(song, args.model or "gpt-4.1", planning_budget=args.planning_budget,
                 planning_estimate=args.planning_estimate)
        elif args.command == "generate":
            generate(song, model=args.model or "gpt-image-2", quality=args.quality,
                     size=args.size, unit_estimate=args.unit_estimate,
                     budget=args.budget, retries=args.retries, scene_number=args.scene,
                     provider_url=args.provider_url)
        else:
            review(song)
    except (OSError, ValueError, RuntimeError, requests.RequestException) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
