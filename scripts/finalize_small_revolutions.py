"""Record the reviewed Small Revolutions image set and provenance."""

import json
from pathlib import Path


SONG = Path(__file__).resolve().parents[1] / "albums/small-revolutions/10-small-revolutions"


def read(name):
    return json.loads((SONG / name).read_text(encoding="utf-8"))


def write(name, data):
    (SONG / name).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


board = read("storyboard.json")
concept = read("visual-concept.json")
quality = read("quality-report.json")

assert len(board["scenes"]) == 24
assert quality["technical_pass_count"] == 24
assert abs(board["scenes"][-1]["end_seconds"] - 237.76) < 0.001

concept["master_status"] = "Approved by user's standing instruction; 237.76-second WAV used"
write("visual-concept.json", concept)

board["timing_method"] = (
    "WAV frame count provides exact total duration; existing LRC lyric onsets anchor "
    "vocal sections; shot subdivisions within instrumentals and transitions are estimated"
)
board["scenes"][2]["image_prompt"] = (
    "Use case: photorealistic-natural. Asset type: one 16:9 cinematic music-video frame. "
    "Intimate counter-level detail: a worn white enamel kettle just beginning to steam "
    "on a modest stovetop, a cream ceramic mug on the narrow timber counter, early pale "
    "morning light through the window and a faint cool blue wall. The woman's hand may "
    "rest near the mug at the frame edge. Observational 35 mm indie-film realism, tactile "
    "imperfections, believable anatomy. No face or torso, phone, text or watermark."
)
write("storyboard.json", board)

manifest = {
    "song": "Small Revolutions",
    "provider": "OpenAI built-in image generation tool",
    "model": "not exposed by built-in tool",
    "source_audio": "output/Small Revolutions.wav",
    "audio_duration_seconds": 237.76,
    "parameters": {
        "prompt_source": "storyboard.json image_prompt; scene 03 targeted revision; scene 24 lighting edit",
        "aspect_ratio_intent": "16:9",
        "delivery_size": [1920, 1080],
        "delivery_transform": "aspect-preserving center crop and resize by Pillow; no stretching",
        "reference_conditioning": "scene 02 woman and scene 06 man used for relevant later frames where supported",
        "transparent_background": False,
    },
    "generation_requests": 26,
    "image_count": 24,
    "status": "complete; 24 final images technically validated and visually reviewed",
    "costs": {
        "actual_usd": None,
        "estimated_usd": None,
        "reason": "built-in tool does not expose billing or per-image prices",
    },
    "scenes": {
        f"{number:02}": {
            "file": f"images/scene-{number:02}.png",
            "status": "approved",
            "attempts": 2 if number in (3, 24) else 1,
            "revision": (
                "new counter-level composition" if number == 3 else
                "night lighting edit" if number == 24 else None
            ),
        }
        for number in range(1, 25)
    },
}
write("generation-manifest.json", manifest)

quality.update({
    "status": "complete",
    "generated_image_count": 24,
    "expected_image_count": 24,
    "contact_sheet": "contact-sheet.jpg",
    "contact_sheet_status": "generated and visually reviewed",
    "visual_review": {
        "lyric_alignment": "pass; recurring objects and locations follow the two narrators' small choices",
        "character_consistency": "pass by contact-sheet review; exact facial identity across independent generations cannot be guaranteed",
        "environment_continuity": "pass by contact-sheet review; corner shop, bus stop, upstairs room and waterfront recur",
        "anatomy": "no obvious large-scale artifacts seen at contact-sheet scale",
        "composition": "pass; wide, medium, detail, over-shoulder and overhead framings",
        "clarity": "pass by contact-sheet review",
        "text_and_watermarks": "no obvious readable text or watermark seen at contact-sheet scale",
        "repetition": "scene 03 regenerated to avoid near-duplicate framing with scene 02",
        "video_compatibility": "all 24 PNGs normalized to 1920x1080; storyboard spans WAV duration",
        "limitations": "Small details may evade contact-sheet review; FFmpeg executable is unavailable in this environment.",
    },
})
write("quality-report.json", quality)
print("Recorded 24 reviewed scenes, 26 generation requests")
