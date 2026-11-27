import json
from pathlib import Path

import pytest
from PIL import Image

from ai_music_studio.visuals import generate, review


def test_generation_requires_cost_estimate_before_api(tmp_path: Path):
    (tmp_path / "storyboard.json").write_text(
        json.dumps({"scenes": [{"number": i, "image_prompt": "test"} for i in range(1, 25)]}),
        encoding="utf-8",
    )
    (tmp_path / "visual-concept.json").write_text("{}", encoding="utf-8")
    with pytest.raises(ValueError, match="exceeds remaining budget"):
        generate(tmp_path, model="x", quality="high", size="1536x864",
                 unit_estimate=.5, budget=10, retries=0, scene_number=None)
    assert not (tmp_path / "generation-manifest.json").exists()


def test_review_reports_24_missing_images_without_claiming_success(tmp_path: Path):
    report = review(tmp_path)
    assert report["passed"] == 0
    assert len(report["scenes"]) == 24
    assert (tmp_path / "quality-report.json").exists()
    assert not (tmp_path / "contact-sheet.jpg").exists()


def test_review_detects_duplicate_and_builds_contact_sheet(tmp_path: Path):
    images = tmp_path / "images"
    images.mkdir()
    Image.new("RGB", (1280, 720), "#223344").save(images / "scene-01.png")
    (images / "scene-02.png").write_bytes((images / "scene-01.png").read_bytes())
    report = review(tmp_path)
    assert report["passed"] == 1
    assert "exact duplicate" in report["scenes"][1]["issues"][0]
    assert (tmp_path / "contact-sheet.jpg").exists()
