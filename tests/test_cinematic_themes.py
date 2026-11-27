import json
import os
import re
import shutil
import subprocess
from dataclasses import replace
from pathlib import Path

import pytest

import lrc_to_ass as converter
from ass_animation import animation_tags
from ass_layout import layout_position
from theme_loader import THEME_NAMES, load_sections, load_theme


@pytest.mark.parametrize("name", THEME_NAMES)
def test_all_builtin_themes_load_and_render(name):
    theme = load_theme(name)
    event = converter.SubtitleEvent(1000, 4000, "నా తెలుగు పాట")
    ass = converter.render_themed_ass(
        [event], themes={name: theme}, default_theme=name, presentation_mode="cinematic"
    )
    assert f"Style: {name}_te" in ass
    assert "నా తెలుగు పాట" in ass
    assert "Dialogue: 0,0:00:01.00,0:00:04.00" in ass


def test_theme_configuration_loading(tmp_path):
    data = json.loads((Path("themes") / "cinematic.json").read_text(encoding="utf-8"))
    data.update({"name": "custom", "font_size": 91, "primary_color": "#AAFFF8E7"})
    path = tmp_path / "custom.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    theme = load_theme("cinematic", path)
    assert theme.name == "custom"
    assert theme.font_size == 91
    assert converter._ass_color(theme.primary_color) == "&HAAE7F8FF&"


def test_invalid_theme_name_and_unknown_property(tmp_path):
    with pytest.raises(ValueError, match="unknown theme"):
        load_theme("neon")
    path = tmp_path / "bad.json"
    path.write_text('{"name":"bad","sparkles":true}', encoding="utf-8")
    with pytest.raises(ValueError, match="unknown theme properties"):
        load_theme("minimal", path)


def test_missing_font_check_is_false_for_impossible_name(tmp_path):
    assert not converter.font_is_installed("Definitely Missing Font 987654", tmp_path)


def test_telugu_and_english_use_separate_fonts_without_unicode_changes():
    theme = replace(
        load_theme("cinematic"),
        telugu_font="Telugu Display Test",
        english_font="English Display Test",
    )
    events = [
        converter.SubtitleEvent(1000, 3000, "వీధిదీపం వెలిగేలోపు"),
        converter.SubtitleEvent(4000, 6000, "Before the streetlight"),
    ]
    ass = converter.render_themed_ass(events, themes={"cinematic": theme}, default_theme="cinematic")
    assert "cinematic_te,Telugu Display Test" in ass
    assert "cinematic_en,English Display Test" in ass
    assert "వీధిదీపం వెలిగేలోపు" in ass


@pytest.mark.parametrize(
    "preset", ["fade", "soft_zoom", "gentle_rise", "slide_left", "slide_right", "dramatic_reveal", "none"]
)
def test_animation_presets_are_valid_and_do_not_conflict(preset):
    theme = load_theme("cinematic")
    position = layout_position("lower_middle", theme, 1920, 1080)
    tags = animation_tags(preset, position, theme, 300)
    assert tags.startswith("{") and tags.endswith("}")
    assert tags.count("{") == tags.count("}") == 1
    assert "\\an5" in tags
    assert not ("\\move(" in tags and "\\pos(" in tags)
    fade = re.search(r"\\fad\((\d+),(\d+)\)", tags)
    if fade:
        assert sum(map(int, fade.groups())) <= 300
    transform = re.search(r"\\t\(0,(\d+),", tags)
    if transform:
        assert int(transform[1]) <= 300


@pytest.mark.parametrize("layout", [
    "bottom_center", "lower_middle", "center", "lower_left", "lower_right",
    "title_center", "title_asymmetric",
])
def test_layouts_stay_inside_safe_frame(layout):
    theme = load_theme("hero")
    position = layout_position(layout, theme, 1920, 1080)
    assert 0 < position.x < 1920
    assert 0 < position.y < 1080
    assert position.alignment in range(1, 10)


def test_sections_switch_themes_without_changing_times(tmp_path):
    path = tmp_path / "sections.json"
    path.write_text(json.dumps({
        "default_theme": "cinematic",
        "sections": [{"start": 4, "end": 8, "theme": "hero", "layout": "title_center"}],
    }), encoding="utf-8")
    config = load_sections(path)
    events = [
        converter.SubtitleEvent(1000, 3000, "verse"),
        converter.SubtitleEvent(5000, 7000, "hook"),
    ]
    themes = {name: load_theme(name) for name in THEME_NAMES}
    ass = converter.render_themed_ass(
        events, themes=themes, default_theme=config.default_theme,
        sections=config.sections, presentation_mode="expressive",
    )
    assert "0:00:01.00,0:00:03.00,cinematic_en" in ass
    assert "0:00:05.00,0:00:07.00,hero_en" in ass
    assert "\\pos(960,540)" in ass


def test_title_is_independent_hero_event():
    themes = {name: load_theme(name) for name in THEME_NAMES}
    lyric = converter.SubtitleEvent(6000, 9000, "lyric")
    ass = converter.render_themed_ass(
        [lyric], themes=themes, default_theme="cinematic",
        title="రేపటికి చిరునామా", title_start_ms=0, title_duration_ms=5000,
    )
    assert "Dialogue: 1,0:00:00.00,0:00:05.00,hero_te" in ass
    assert "Dialogue: 0,0:00:06.00,0:00:09.00,cinematic_en" in ass


def test_explicit_title_elements_are_independently_staggered():
    themes = {name: load_theme(name) for name in THEME_NAMES}
    ass = converter.render_themed_ass(
        [], themes=themes, default_theme="cinematic",
        title="రేపటికి|చిరునామా", title_duration_ms=4000,
    )
    assert ass.count("Dialogue: 1") == 2
    assert "\\an4\\pos(190,454)" in ass
    assert "\\an6\\pos(1730,626)" in ass
    assert "రేపటికి" in ass and "చిరునామా" in ass


def test_resolution_scales_typography_and_safe_position():
    theme = load_theme("cinematic")
    ass = converter.render_themed_ass(
        [converter.SubtitleEvent(0, 2000, "test")],
        themes={"cinematic": theme}, default_theme="cinematic", width=960, height=540,
    )
    assert "PlayResX: 960" in ass
    assert "cinematic_en,Noto Serif,36" in ass
    assert "\\pos(480,389)" in ass


def test_srt_stays_plain_and_unchanged_by_themes():
    events = [converter.SubtitleEvent(1234, 4321, "నా {పాట}")]
    before = converter.render_srt(events)
    converter.render_themed_ass(
        events, themes={"hero": load_theme("hero")}, default_theme="hero",
        presentation_mode="expressive",
    )
    assert converter.render_srt(events) == before
    assert "{పాట}" in before and "\\pos" not in before


def test_cli_theme_options_preserve_computed_lyric_times(tmp_path):
    source = tmp_path / "song.lrc"
    source.write_text("[00:01.234]one\n[00:04.567]two", encoding="utf-8")
    output = tmp_path / "song.ass"
    result = converter.main([
        "--input", str(source), "--output", str(output), "--theme", "kinetic",
        "--animation", "slide_right", "--layout", "lower_right", "--overwrite",
    ])
    assert result == 0
    ass = output.read_text(encoding="utf-8")
    assert "0:00:01.23,0:00:04.47,kinetic_en" in ass
    assert "0:00:04.57,0:00:08.57,kinetic_en" in ass
    assert "\\move(" in ass


def test_long_telugu_wraps_only_at_whitespace():
    text = "తెలుగు పదాలతో అందమైన పొడవైన కవితాత్మకమైన పాట పంక్తి"
    wrapped = converter.escape_ass_text(text, max_characters=20)
    assert wrapped.count(r"\N") == 1
    assert wrapped.replace(r"\N", " ") == text


@pytest.mark.integration
@pytest.mark.skipif(
    not shutil.which("ffmpeg") or os.getenv("RUN_FFMPEG_TESTS") != "1",
    reason="set RUN_FFMPEG_TESTS=1 and install FFmpeg/libass",
)
def test_ffmpeg_libass_can_render_a_real_frame(tmp_path):
    ass_path = tmp_path / "preview.ass"
    png_path = tmp_path / "preview.png"
    theme = load_theme("cinematic")
    ass_path.write_text(converter.render_themed_ass(
        [converter.SubtitleEvent(0, 2000, "తెలుగు preview")],
        themes={"cinematic": theme}, default_theme="cinematic", width=640, height=360,
        presentation_mode="cinematic",
    ), encoding="utf-8")
    ass_filter = converter._ffmpeg_filter(ass_path, None)
    subprocess.run([
        shutil.which("ffmpeg"), "-y", "-hide_banner", "-loglevel", "error",
        "-f", "lavfi", "-i", "color=c=navy:s=640x360:d=1",
        "-vf", ass_filter, "-frames:v", "1", str(png_path),
    ], check=True)
    assert png_path.stat().st_size > 0
