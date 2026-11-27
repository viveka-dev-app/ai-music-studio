"""Record the reviewed Exit Interview image set and generation provenance."""
from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path

from ai_music_studio.visuals import review, song_inputs, write_json

song = Path(__file__).resolve().parents[1] / "albums/small-revolutions/03-exit-interview"
board = json.loads((song / "storyboard.json").read_text(encoding="utf-8"))
assert len(board["scenes"]) == 24
assert abs(board["duration_seconds"] - song_inputs(song)["duration"]) < 0.001
report = review(song)
assert report["passed"] == 24
for row in report["scenes"]:
    row["visual_review"] = "approved on contact sheet"
    row["approved"] = True
report["approved_count"] = 24
report["manual_review_required"] = []
report["visual_review"] = {
    "scope": "All 24 frames reviewed on contact sheet",
    "criteria": ["lyric and emotional fit", "character and location continuity",
                 "anatomy at review scale", "composition variety", "no visible text or watermarks"],
    "flagged_issues": [],
    "limitations": "Small artifacts may escape contact-sheet review; independently generated faces cannot be guaranteed identical.",
}
write_json(song / "quality-report.json", report)
manifest = {
    "created_at": datetime.now(UTC).isoformat(),
    "provider": "OpenAI built-in image generation tool",
    "model": "not exposed by built-in tool",
    "parameters": {
        "prompt_source": "storyboard.json image_prompt",
        "transparent_background": False,
        "requested_aspect_ratio": "16:9",
        "native_size": [1672, 941],
        "delivery_size": [1920, 1080],
        "normalization": "aspect-preserving center crop and Lanczos resize; no distortion",
        "reference_conditioning": "none; detailed identity descriptions repeated in prompts",
    },
    "costs": {"actual_usd": None, "estimated_usd": None,
              "reason": "Built-in tool does not expose billing or per-image prices"},
    "generation_requests": 24,
    "image_count": 24,
    "status": "complete; 24 visually approved final images",
    "scenes": {str(row["scene"]): {
        "file": f"images/scene-{row['scene']:02}.png",
        "status": "approved", "attempts": 1,
        "native_size": [1672, 941], "delivered_size": row["size"],
        "sha256": row["sha256"], "cost_usd": None,
    } for row in report["scenes"]},
}
write_json(song / "generation-manifest.json", manifest)
(song / "images/shot_manifest.md").write_text(
    "# Exit Interview — 24-scene storyboard\n\n"
    "24 generated and visually reviewed PNGs. See `../visual-concept.json` for the "
    "continuity bible, `../storyboard.json` for prompts and timing, "
    "`../contact-sheet.jpg` for the sequence, and `../quality-report.json` for validation.\n",
    encoding="utf-8",
)
print("Approved 24 images at 1920x1080")
