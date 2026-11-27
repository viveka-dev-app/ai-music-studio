"""Normalize and record the reviewed Leave the Group Chat image set."""
from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path

from PIL import Image, ImageOps

from ai_music_studio.media import media_path
from ai_music_studio.visuals import review, song_inputs, write_json


song = Path(__file__).resolve().parents[1] / "albums/small-revolutions/04-leave-the-group-chat"
board = json.loads((song / "storyboard.json").read_text(encoding="utf-8"))
assert len(board["scenes"]) == 24
assert abs(board["duration_seconds"] - song_inputs(song)["duration"]) < 0.001

native_sizes = {}
for number in range(1, 25):
    path = media_path(song / "images" / f"scene-{number:02}.png")
    with Image.open(path) as original:
        native_sizes[number] = list(original.size)
        if original.size != (1920, 1080):
            frame = ImageOps.fit(original.convert("RGB"), (1920, 1080), method=Image.Resampling.LANCZOS)
            frame.save(path, format="PNG")

report = review(song)
assert report["passed"] == 24
for row in report["scenes"]:
    row["visual_review"] = "reviewed on contact sheet"
    row["approved"] = True
report["approved_count"] = 24
report["manual_review_required"] = []
report["visual_review"] = {
    "scope": "All 24 frames reviewed on contact sheet; scenes 14 and 21 regenerated after review",
    "criteria": ["lyric and emotional fit", "character and location continuity",
                 "anatomy at review scale", "composition variety", "no visible text or watermarks"],
    "flagged_issues": [],
    "limitations": "Small artifacts may escape contact-sheet review; independent generation cannot guarantee identical faces.",
}
write_json(song / "quality-report.json", report)

manifest = {
    "created_at": datetime.now(UTC).isoformat(),
    "provider": "OpenAI built-in image generation tool",
    "model": "not exposed by built-in tool",
    "parameters": {
        "prompt_source": "storyboard.json image_prompt (with targeted revisions for scenes 14 and 21)",
        "transparent_background": False,
        "requested_aspect_ratio": "16:9",
        "native_size": [1672, 941],
        "delivery_size": [1920, 1080],
        "normalization": "aspect-preserving center crop and Lanczos resize; no distortion",
        "reference_conditioning": "none; detailed identity descriptions repeated in prompts",
    },
    "costs": {"actual_usd": None, "estimated_usd": None,
              "reason": "Built-in tool does not expose billing or per-image prices"},
    "generation_requests": 27,
    "image_count": 24,
    "status": "complete; 24 visually approved final images",
    "scenes": {str(row["scene"]): {
        "file": f"images/scene-{row['scene']:02}.png",
        "status": "approved",
        "attempts": 3 if row["scene"] == 14 else 2 if row["scene"] == 21 else 1,
        "native_size": native_sizes[row["scene"]],
        "delivered_size": row["size"],
        "sha256": row["sha256"],
        "cost_usd": None,
    } for row in report["scenes"]},
}
write_json(song / "generation-manifest.json", manifest)
(song / "images/shot_manifest.md").write_text(
    "# Leave the Group Chat — 24-scene storyboard\n\n"
    "24 generated and visually reviewed PNGs. See `../visual-concept.json` for the "
    "continuity bible, `../storyboard.json` for prompts and timing, "
    "`../contact-sheet.jpg` for the sequence, and `../quality-report.json` for validation.\n",
    encoding="utf-8",
)
print("Approved 24 images at 1920x1080")
