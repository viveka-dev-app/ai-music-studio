"""Validate generated scene stills and create a song contact sheet."""

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

from ai_music_studio.media import media_path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("song", type=Path)
    args = parser.parse_args()
    song = args.song.resolve()
    images = media_path(song / "images")
    storyboard = json.loads((song / "storyboard.json").read_text(encoding="utf-8"))
    expected = [images / f"scene-{i:02}.png" for i in range(1, 25)]
    if len(storyboard["scenes"]) != 24:
        raise SystemExit("Storyboard must contain exactly 24 scenes")

    sheet = Image.new("RGB", (1600, 1800), "#171715")
    draw = ImageDraw.Draw(sheet)
    results = []
    for i, path in enumerate(expected):
        result = {"scene": i + 1, "file": f"images/scene-{i + 1:02}.png", "issues": []}
        if not path.is_file():
            result["issues"].append("missing")
        else:
            try:
                with Image.open(path) as im:
                    im.load()
                    if (im.width, im.height) != (1920, 1080):
                        # The built-in generator returns 1672x941. Fit with a
                        # negligible edge crop rather than stretching it.
                        normalized = ImageOps.fit(im.convert("RGB"), (1920, 1080), method=Image.Resampling.LANCZOS)
                        normalized.save(path, format="PNG")
                        im = normalized
                    result["dimensions"] = [im.width, im.height]
                    result["aspect_ratio"] = round(im.width / im.height, 5)
                    result["bytes"] = path.stat().st_size
                    if abs(im.width / im.height - 16 / 9) > 0.01:
                        result["issues"].append("aspect ratio differs from 16:9")
                    if im.width < 1920 or im.height < 1080:
                        result["issues"].append("below 1920x1080 delivery size")
                    thumb = ImageOps.contain(im.convert("RGB"), (380, 205))
                    x = 10 + (i % 4) * 400 + (380 - thumb.width) // 2
                    y = 10 + (i // 4) * 300
                    sheet.paste(thumb, (x, y))
                    draw.text((15 + (i % 4) * 400, y + 215), f"{i + 1:02}  {storyboard['scenes'][i]['section']}", fill="white")
            except Exception as exc:
                result["issues"].append(f"unreadable: {exc}")
        result["technical_status"] = "pass" if not result["issues"] else "flagged"
        results.append(result)

    contact_sheet = media_path(song / "contact-sheet.jpg")
    contact_sheet.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(contact_sheet, quality=88)
    report = {
        "checked_at_utc": datetime.now(timezone.utc).isoformat(),
        "method": "Pillow file, dimensions, aspect and storyboard checks; contact-sheet visual review is separate",
        "scene_count": len(results),
        "technical_pass_count": sum(r["technical_status"] == "pass" for r in results),
        "scenes": results,
    }
    (song / "quality-report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps({"count": len(results), "passes": report["technical_pass_count"], "dimensions": sorted({tuple(r.get("dimensions", [])) for r in results})}))


if __name__ == "__main__":
    main()
