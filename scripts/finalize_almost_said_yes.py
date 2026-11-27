"""Normalize and validate the approved Almost Said Yes image set."""
from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path

from PIL import Image, ImageOps

from ai_music_studio.media import media_path
from ai_music_studio.visuals import COUNT, review, song_inputs, write_json

ROOT = Path(__file__).resolve().parents[1]
SONG = ROOT / "albums/small-revolutions/01-almost-said-yes"
IMAGES = media_path(SONG / "images")

board = json.loads((SONG / "storyboard.json").read_text(encoding="utf-8"))
assert len(board["scenes"]) == COUNT
assert abs(board["duration_seconds"] - song_inputs(SONG)["duration"]) < 0.001

native_sizes = {}
for number in range(1, COUNT + 1):
    path = IMAGES / f"scene-{number:02}.png"
    with Image.open(path) as source:
        native_sizes[str(number)] = list(source.size)
        if source.size != (1920, 1080):
            # The built-in generator returns 1672x941. Crop under one source pixel
            # vertically, then resize with Lanczos. The frame is never stretched.
            output = ImageOps.fit(source.convert("RGB"), (1920, 1080), Image.Resampling.LANCZOS)
            temp = path.with_suffix(".normalized.png")
            output.save(temp, format="PNG", optimize=True)
            temp.replace(path)

report = review(SONG)
assert report["passed"] == COUNT, "Technical review failed"
for row in report["scenes"]:
    row["visual_review"] = "approved on contact sheet"
    row["approved"] = True
report["manual_review_required"] = []
report["visual_review"] = {
    "scope": "All 24 frames reviewed on contact sheet; selected decision and rehearsal close-ups inspected full size",
    "criteria": ["lyric and emotional fit", "character and location continuity", "anatomy visible at review scale", "composition variety", "no visible captions or watermarks"],
    "resolved_flags": [
        {"scene": 1, "issue": "bridge design differed from recurring location", "action": "regenerated"},
        {"scene": 17, "issue": "composition repeated establishing frame", "action": "regenerated"},
        {"scene": 20, "issue": "interview jacket returned after wardrobe change", "action": "edited wardrobe"},
        {"scene": 23, "issue": "outro view repeated establishing frame", "action": "regenerated"}
    ],
    "limitations": "A contact-sheet review cannot guarantee that every tiny image detail is artifact-free; exact character identity across independent generations cannot be guaranteed."
}
report["approved_count"] = COUNT
write_json(SONG / "quality-report.json", report)

manifest = {
    "created_at": datetime.now(UTC).isoformat(),
    "provider": "OpenAI built-in image generation tool",
    "model": "not exposed by built-in tool",
    "parameters": {
        "transparent_background": False,
        "requested_aspect_ratio": "16:9",
        "native_size": [1672, 941],
        "delivery_size": [1920, 1080],
        "normalization": "aspect-preserving center crop of less than one source pixel vertically, Lanczos upscale; no distortion",
        "identity_references": "Local generated image references used where suitable; continuity reviewed visually"
    },
    "costs": {"actual_usd": None, "estimated_usd": None, "reason": "The built-in image generation tool did not expose billing or per-image prices"},
    "generation_requests": 28,
    "image_count": COUNT,
    "status": "complete; 24 visually approved final images",
    "scenes": {}
}
for row in report["scenes"]:
    number = row["scene"]
    manifest["scenes"][str(number)] = {
        "file": f"images/scene-{number:02}.png",
        "status": "approved",
        "attempts": 2 if number in (1, 17, 20, 23) else 1,
        "native_size": native_sizes[str(number)],
        "delivered_size": row["size"],
        "sha256": row["sha256"],
        "cost_usd": None
    }
write_json(SONG / "generation-manifest.json", manifest)
print(f"Approved {report['approved_count']} images at 1920x1080")
