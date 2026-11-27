#!/usr/bin/env python3
"""Convert line-timed LRC lyrics to styled ASS (and optionally SRT)."""

from __future__ import annotations

import argparse
import logging
import os
import re
import shutil
import subprocess
import sys
from collections.abc import Sequence
from dataclasses import dataclass, field, replace
from pathlib import Path

from ass_animation import animation_tags
from ass_layout import layout_position
from theme_loader import (
    ANIMATIONS,
    LAYOUTS,
    THEME_NAMES,
    Section,
    Theme,
    load_sections,
    load_theme,
)

LOGGER = logging.getLogger("lrc_to_ass")

TIMESTAMP_RE = re.compile(r"\[(\d+):(\d{1,2})(?:[.:](\d{1,3}))?\]")
TAG_RE = re.compile(r"^\[([A-Za-z]+):(.*)\]\s*$")
TELUGU_RE = re.compile(r"[\u0C00-\u0C7F]")


@dataclass(frozen=True, order=True)
class LyricEntry:
    start_ms: int
    text: str = field(compare=False)
    source_line: int = field(default=0, compare=False)


@dataclass(frozen=True)
class SubtitleEvent:
    start_ms: int
    end_ms: int
    text: str


@dataclass
class LRCResult:
    entries: list[LyricEntry]
    metadata: dict[str, str]
    warnings: list[str]


@dataclass(frozen=True)
class StyleOptions:
    font: str
    font_size: int = 54
    color: str = "#FFFFFF"
    outline: float = 2.5
    shadow: float = 1.0
    margin_v: int = 110
    margin_h: int = 100
    fade_in_ms: int = 150
    fade_out_ms: int = 150
    width: int = 1920
    height: int = 1080


def _fraction_to_ms(value: str | None) -> int:
    if not value:
        return 0
    return int(value.ljust(3, "0"))


def parse_lrc(text: str, *, ignore_empty: bool = True) -> LRCResult:
    """Parse LRC text without modifying its Unicode content."""
    text = text.lstrip("\ufeff")
    raw_entries: list[LyricEntry] = []
    metadata: dict[str, str] = {}
    warnings: list[str] = []
    offset_ms = 0

    for line_number, raw_line in enumerate(text.splitlines(), 1):
        line = raw_line.strip()
        if not line:
            continue
        timestamps = list(TIMESTAMP_RE.finditer(line))
        if timestamps:
            lyric = TIMESTAMP_RE.sub("", line).strip()
            if not lyric and ignore_empty:
                continue
            for match in timestamps:
                minutes, seconds = int(match[1]), int(match[2])
                if seconds >= 60:
                    warnings.append(f"line {line_number}: invalid seconds in timestamp; skipped")
                    continue
                start = (minutes * 60 + seconds) * 1000 + _fraction_to_ms(match[3])
                raw_entries.append(LyricEntry(start, lyric, line_number))
            continue

        tag = TAG_RE.match(line)
        if tag:
            key, value = tag[1].lower(), tag[2].strip()
            metadata[key] = value
            if key == "offset":
                try:
                    offset_ms = int(value)
                except ValueError:
                    warnings.append(f"line {line_number}: invalid offset {value!r}; ignored")
                    offset_ms = 0
            continue

        if "[" in line or "]" in line:
            warnings.append(f"line {line_number}: malformed LRC line; skipped")
        else:
            warnings.append(f"line {line_number}: text has no timestamp; skipped")

    entries: list[LyricEntry] = []
    for entry in raw_entries:
        adjusted = entry.start_ms + offset_ms
        if adjusted < 0:
            warnings.append(
                f"line {entry.source_line}: timestamp became negative after offset; clamped to zero"
            )
            adjusted = 0
        entries.append(LyricEntry(adjusted, entry.text, entry.source_line))
    entries.sort()
    return LRCResult(entries, metadata, warnings)


def read_lrc(path: Path) -> LRCResult:
    try:
        return parse_lrc(path.read_text(encoding="utf-8-sig"))
    except UnicodeDecodeError as exc:
        raise ValueError(f"{path} is not valid UTF-8: {exc}") from exc


def compute_events(
    entries: Sequence[LyricEntry],
    *,
    max_duration_ms: int = 5000,
    gap_ms: int = 100,
    final_duration_ms: int = 4000,
    song_duration_ms: int | None = None,
) -> list[SubtitleEvent]:
    """Infer safe line end times from the following LRC start time."""
    if min(max_duration_ms, final_duration_ms) <= 0 or gap_ms < 0:
        raise ValueError("durations must be positive and gap must be non-negative")
    events: list[SubtitleEvent] = []
    for index, entry in enumerate(entries):
        if song_duration_ms is not None and entry.start_ms >= song_duration_ms:
            continue
        if index + 1 < len(entries):
            next_start = entries[index + 1].start_ms
            end = min(entry.start_ms + max_duration_ms, max(entry.start_ms, next_start - gap_ms))
        else:
            end = entry.start_ms + final_duration_ms
        if song_duration_ms is not None:
            end = min(end, song_duration_ms)
        # Closely spaced/duplicate timestamps may leave no drawable interval.
        if end - entry.start_ms < 10:
            LOGGER.warning(
                "Skipping lyric shorter than ASS centisecond precision at %d ms (source line %d)",
                entry.start_ms,
                entry.source_line,
            )
            continue
        events.append(SubtitleEvent(entry.start_ms, end, entry.text))
    return events


def detect_language(entries: Sequence[LyricEntry]) -> str:
    return "te" if any(TELUGU_RE.search(entry.text) for entry in entries) else "en"


def _ass_color(value: str) -> str:
    value = value.strip()
    if re.fullmatch(r"&H[0-9A-Fa-f]{8}&", value):
        return value.upper()
    match = re.fullmatch(r"#?([0-9A-Fa-f]{6}|[0-9A-Fa-f]{8})", value)
    if not match:
        raise ValueError("color must be #RRGGBB, #AARRGGBB, or &HAABBGGRR&")
    color = match[1]
    alpha, rgb = (color[:2], color[2:]) if len(color) == 8 else ("00", color)
    return f"&H{alpha}{rgb[4:6]}{rgb[2:4]}{rgb[0:2]}&".upper()


def _ass_time(milliseconds: int) -> str:
    # ASS uses centiseconds. Half-up rounding gives closer musical timing.
    centiseconds = (milliseconds + 5) // 10
    hours, rem = divmod(centiseconds, 360_000)
    minutes, rem = divmod(rem, 6_000)
    seconds, cs = divmod(rem, 100)
    return f"{hours}:{minutes:02d}:{seconds:02d}.{cs:02d}"


def _srt_time(milliseconds: int) -> str:
    hours, rem = divmod(milliseconds, 3_600_000)
    minutes, rem = divmod(rem, 60_000)
    seconds, ms = divmod(rem, 1000)
    return f"{hours:02d}:{minutes:02d}:{seconds:02d},{ms:03d}"


def _wrap_two_lines(text: str, max_characters: int) -> str:
    """Wrap only at whitespace, so Unicode grapheme clusters are never split."""
    normalized = " ".join(text.replace("\r", " ").replace("\n", " ").split())
    if len(normalized) <= max_characters or " " not in normalized:
        return normalized
    spaces = [i for i, char in enumerate(normalized) if char == " "]
    midpoint = len(normalized) / 2
    split_at = min(spaces, key=lambda i: abs(i - midpoint))
    return normalized[:split_at] + r"\N" + normalized[split_at + 1 :]


def escape_ass_text(text: str, *, max_characters: int = 52) -> str:
    escaped = text.replace("\\", r"\\").replace("{", r"\{").replace("}", r"\}")
    return _wrap_two_lines(escaped, max_characters)


def render_ass(events: Sequence[SubtitleEvent], style: StyleOptions) -> str:
    primary = _ass_color(style.color)
    header = f"""[Script Info]
; Generated by lrc_to_ass.py
ScriptType: v4.00+
PlayResX: {style.width}
PlayResY: {style.height}
WrapStyle: 0
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Lyrics,{style.font},{style.font_size},{primary},{primary},&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,{style.outline:g},{style.shadow:g},2,{style.margin_h},{style.margin_h},{style.margin_v},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines: list[str] = [header]
    for event in events:
        duration = event.end_ms - event.start_ms
        fade_in = min(style.fade_in_ms, duration // 2)
        fade_out = min(style.fade_out_ms, duration - fade_in)
        fade = f"{{\\fad({fade_in},{fade_out})}}" if fade_in or fade_out else ""
        text = escape_ass_text(event.text)
        lines.append(
            f"Dialogue: 0,{_ass_time(event.start_ms)},{_ass_time(event.end_ms)},"
            f"Lyrics,,0,0,0,,{fade}{text}\n"
        )
    return "".join(lines)


def _theme_font(theme: Theme, language: str) -> str:
    return theme.telugu_font if language == "te" else theme.english_font


def _theme_style_line(theme: Theme, language: str, width: int, height: int) -> str:
    scale = min(width / 1920, height / 1080)
    font_size = max(1, round(theme.font_size * scale))
    bold = -1 if theme.font_weight >= 600 else 0
    style_name = f"{theme.name}_{language}"
    return (
        f"Style: {style_name},{_theme_font(theme, language)},{font_size},"
        f"{_ass_color(theme.primary_color)},{_ass_color(theme.accent_color)},"
        f"{_ass_color(theme.outline_color)},{_ass_color(theme.shadow_color)},"
        f"{bold},0,0,0,100,100,0,0,1,{theme.outline_width:g},{theme.shadow_depth:g},"
        f"2,{round(theme.margin_h * width / 1920)},{round(theme.margin_h * width / 1920)},"
        f"{round(theme.margin_v * height / 1080)},1\n"
    )


def _section_for_event(start_ms: int, sections: Sequence[Section]) -> Section | None:
    return next(
        (section for section in sections if section.start_ms <= start_ms < section.end_ms),
        None,
    )


def render_themed_ass(
    events: Sequence[SubtitleEvent],
    *,
    themes: dict[str, Theme],
    default_theme: str,
    sections: Sequence[Section] = (),
    width: int = 1920,
    height: int = 1080,
    presentation_mode: str = "standard",
    animation: str | None = None,
    layout: str | None = None,
    title: str | None = None,
    title_start_ms: int = 0,
    title_duration_ms: int = 5000,
) -> str:
    """Render theme-selected events without modifying their computed timing."""
    used_names = {default_theme, *(section.theme for section in sections)}
    if title:
        used_names.add("hero")
    missing = used_names - themes.keys()
    if missing:
        raise ValueError(f"themes not loaded: {', '.join(sorted(missing))}")
    header = f"""[Script Info]
; Generated by lrc_to_ass.py cinematic typography engine
ScriptType: v4.00+
PlayResX: {width}
PlayResY: {height}
WrapStyle: 0
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
"""
    style_lines = [
        _theme_style_line(themes[name], language, width, height)
        for name in sorted(used_names)
        for language in ("te", "en")
    ]
    lines = [header, *style_lines, "\n[Events]\n", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"]

    render_items: list[tuple[SubtitleEvent, str, str | None, str | None, bool]] = []
    if title:
        title_parts = [part.strip() for part in title.split("|") if part.strip()]
        for part in title_parts:
            render_items.append((
                SubtitleEvent(title_start_ms, title_start_ms + title_duration_ms, part),
                "hero", "dramatic_reveal",
                "title_asymmetric" if len(title_parts) > 1 else "title_center", True,
            ))
    for event in events:
        section = _section_for_event(event.start_ms, sections)
        render_items.append((
            event,
            section.theme if section else default_theme,
            section.animation if section else None,
            section.layout if section else None,
            False,
        ))

    for index, (event, theme_name, section_animation, section_layout, is_title) in enumerate(render_items):
        theme = themes[theme_name]
        language = "te" if TELUGU_RE.search(event.text) else "en"
        chosen_animation = section_animation or animation or theme.entrance_animation
        if presentation_mode == "standard" and animation is None and section_animation is None:
            chosen_animation = "fade"
        chosen_layout = section_layout or layout or theme.layout
        position = layout_position(chosen_layout, theme, width, height, event_index=index)
        tags = animation_tags(chosen_animation, position, theme, event.end_ms - event.start_ms)
        text = escape_ass_text(event.text, max_characters=theme.max_characters)
        layer = 1 if is_title else 0
        lines.append(
            f"Dialogue: {layer},{_ass_time(event.start_ms)},{_ass_time(event.end_ms)},"
            f"{theme_name}_{language},,0,0,0,,{tags}{text}\n"
        )
    return "".join(lines)


def render_srt(events: Sequence[SubtitleEvent]) -> str:
    blocks = [
        f"{number}\n{_srt_time(event.start_ms)} --> {_srt_time(event.end_ms)}\n{event.text}\n"
        for number, event in enumerate(events, 1)
    ]
    return "\n".join(blocks)


def _font_search_roots(extra: Path | None) -> list[Path]:
    roots: list[Path] = []
    if extra:
        roots.append(extra)
    if sys.platform == "win32":
        roots.append(Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts")
    elif sys.platform == "darwin":
        roots.extend([Path("/Library/Fonts"), Path.home() / "Library/Fonts"])
    else:
        roots.extend([Path("/usr/share/fonts"), Path("/usr/local/share/fonts"), Path.home() / ".fonts"])
    return roots


def font_is_installed(font: str, fonts_dir: Path | None = None) -> bool:
    needle = re.sub(r"[^a-z0-9]", "", font.lower())
    for root in _font_search_roots(fonts_dir):
        if not root.is_dir():
            continue
        try:
            for path in root.rglob("*"):
                if path.suffix.lower() in {".ttf", ".otf", ".ttc"}:
                    stem = re.sub(r"[^a-z0-9]", "", path.stem.lower())
                    if needle in stem:
                        return True
        except OSError:
            continue
    return False


def _write(path: Path, content: str, *, overwrite: bool, dry_run: bool) -> None:
    if dry_run:
        LOGGER.info("Would %s %s", "replace" if path.exists() else "write", path)
        return
    if path.exists() and not overwrite:
        raise FileExistsError(f"output exists (use --overwrite): {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8", newline="\n")


def convert_file(
    input_path: Path,
    output_path: Path,
    *,
    language: str,
    font: str | None,
    style_args: argparse.Namespace,
    srt_output: Path | None = None,
) -> tuple[list[SubtitleEvent], list[str]]:
    parsed = read_lrc(input_path)
    actual_language = detect_language(parsed.entries) if language == "auto" else language
    events = compute_events(
        parsed.entries,
        max_duration_ms=round(style_args.max_duration * 1000),
        gap_ms=style_args.gap,
        final_duration_ms=round(style_args.final_duration * 1000),
        song_duration_ms=(round(style_args.song_duration * 1000) if style_args.song_duration else None),
    )
    section_config = load_sections(style_args.sections_config)
    selected_name = style_args.theme or section_config.default_theme or "minimal"
    selected = load_theme(selected_name, style_args.theme_config)
    if style_args.theme_config and selected.name != selected_name:
        selected = replace(selected, name=selected_name)
    themes = {name: load_theme(name) for name in THEME_NAMES}
    themes[selected_name] = selected
    for name, theme in tuple(themes.items()):
        themes[name] = replace(
            theme,
            telugu_font=style_args.telugu_font or font or theme.telugu_font,
            english_font=style_args.english_font or font or theme.english_font,
            font_size=style_args.font_size if style_args.font_size is not None else theme.font_size,
            primary_color=style_args.color or theme.primary_color,
            outline_width=(
                style_args.outline if style_args.outline is not None else theme.outline_width
            ),
            shadow_depth=style_args.shadow if style_args.shadow is not None else theme.shadow_depth,
            margin_v=style_args.margin_v if style_args.margin_v is not None else theme.margin_v,
            margin_h=style_args.margin_h if style_args.margin_h is not None else theme.margin_h,
            fade_in_ms=style_args.fade_in if style_args.fade_in is not None else theme.fade_in_ms,
            fade_out_ms=(
                style_args.fade_out if style_args.fade_out is not None else theme.fade_out_ms
            ),
        )
    content = render_themed_ass(
        events,
        themes=themes,
        default_theme=selected_name,
        sections=section_config.sections,
        width=style_args.resolution[0],
        height=style_args.resolution[1],
        presentation_mode=style_args.presentation_mode,
        animation=style_args.animation,
        layout=style_args.layout,
        title=style_args.title,
        title_start_ms=round(style_args.title_start * 1000),
        title_duration_ms=round(style_args.title_duration * 1000),
    )
    _write(output_path, content, overwrite=style_args.overwrite, dry_run=style_args.dry_run)
    if srt_output:
        _write(srt_output, render_srt(events), overwrite=style_args.overwrite, dry_run=style_args.dry_run)
    used_names = {selected_name, *(section.theme for section in section_config.sections)}
    if style_args.title:
        used_names.add("hero")
    for name in used_names:
        requested_font = _theme_font(themes[name], actual_language)
        if not font_is_installed(requested_font, style_args.fonts_dir):
            parsed.warnings.append(
                f"font {requested_font!r} for theme {name!r} was not found; libass may use a fallback"
            )
    return events, parsed.warnings


def _resolution(value: str) -> tuple[int, int]:
    match = re.fullmatch(r"(\d+)[xX](\d+)", value)
    if not match or min(map(int, match.groups())) <= 0:
        raise argparse.ArgumentTypeError("resolution must look like 1920x1080")
    return int(match[1]), int(match[2])


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--input", type=Path, help="input .lrc file")
    source.add_argument("--input-dir", type=Path, help="directory of .lrc files")
    source.add_argument(
        "--album",
        type=Path,
        help="album directory; recursively find .lrc files and write ASS beside each one",
    )
    parser.add_argument("--output", type=Path, help="output .ass file (single-file mode)")
    parser.add_argument(
        "--output-dir",
        type=Path,
        help="batch output directory; album mode preserves paths relative to the album",
    )
    parser.add_argument("--srt-output", type=Path, help="optional SRT output (single-file mode)")
    parser.add_argument("--language", choices=("te", "en", "auto"), default="auto")
    parser.add_argument("--font", help="font family for both languages (backward compatible)")
    parser.add_argument("--telugu-font", help="Telugu font family override")
    parser.add_argument("--english-font", help="English font family override")
    parser.add_argument("--fonts-dir", type=Path, help="additional font directory for checks/preview")
    parser.add_argument("--font-size", type=int)
    parser.add_argument("--color")
    parser.add_argument("--outline", type=float)
    parser.add_argument("--shadow", type=float)
    parser.add_argument("--margin-v", type=int)
    parser.add_argument("--margin-h", type=int)
    parser.add_argument("--fade-in", type=int, metavar="MS")
    parser.add_argument("--fade-out", type=int, metavar="MS")
    parser.add_argument("--resolution", type=_resolution, default=(1920, 1080), metavar="WIDTHxHEIGHT")
    parser.add_argument("--max-duration", type=float, default=5.0, metavar="SECONDS")
    parser.add_argument("--gap", type=int, default=100, metavar="MS")
    parser.add_argument("--final-duration", type=float, default=4.0, metavar="SECONDS")
    parser.add_argument("--song-duration", type=float, metavar="SECONDS")
    parser.add_argument("--theme", choices=THEME_NAMES, help="typography theme (default: minimal)")
    parser.add_argument("--theme-config", type=Path, help="custom theme JSON")
    parser.add_argument(
        "--presentation-mode", choices=("standard", "cinematic", "expressive", "title"),
        default="standard",
    )
    parser.add_argument("--animation", choices=ANIMATIONS, help="override entrance animation")
    parser.add_argument("--layout", choices=LAYOUTS, help="override layout preset")
    parser.add_argument("--title", help="optional independent hero-style song title")
    parser.add_argument("--title-start", type=float, default=0.0, metavar="SECONDS")
    parser.add_argument("--title-duration", type=float, default=5.0, metavar="SECONDS")
    parser.add_argument("--sections-config", type=Path, help="section theme mapping JSON")
    parser.add_argument("--preview", action="store_true", help="render preview using --preview-input/output")
    parser.add_argument("--preview-input", type=Path, help="video to use for an FFmpeg preview")
    parser.add_argument("--preview-output", type=Path, help="preview MP4 path")
    parser.add_argument("--preview-start", type=float, default=0.0, metavar="SECONDS")
    parser.add_argument("--preview-duration", type=float, default=15.0, metavar="SECONDS")
    parser.add_argument("--overwrite", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--verbose", action="store_true")
    return parser


def _validate_args(parser: argparse.ArgumentParser, args: argparse.Namespace) -> None:
    if args.input and not args.output:
        parser.error("--output is required with --input")
    if args.input_dir and not args.output_dir:
        parser.error("--output-dir is required with --input-dir")
    if (args.input_dir or args.album) and args.srt_output:
        parser.error("--srt-output is only available in single-file mode")
    if args.album and args.output:
        parser.error("--output cannot be used with --album; ASS files are written per track")
    if args.album and not args.album.is_dir():
        parser.error(f"album directory does not exist: {args.album}")
    if bool(args.preview_input) != bool(args.preview_output):
        parser.error("--preview-input and --preview-output must be used together")
    if args.preview_input and (args.input_dir or args.album):
        parser.error("preview is only available in single-file mode")
    numeric_styles = [args.fade_in, args.fade_out, args.margin_v, args.margin_h]
    if (args.font_size is not None and args.font_size <= 0) or any(
        value is not None and value < 0 for value in numeric_styles
    ):
        parser.error("style sizes, margins, and fades must be non-negative")
    if args.color:
        try:
            _ass_color(args.color)
        except ValueError as exc:
            parser.error(str(exc))
    if args.title_start < 0 or args.title_duration <= 0:
        parser.error("--title-start must be non-negative and --title-duration must be positive")
    if args.preview and not args.preview_input:
        parser.error("--preview requires --preview-input and --preview-output")


def _ffmpeg_filter(path: Path, fonts_dir: Path | None) -> str:
    def escape(value: str) -> str:
        return value.replace("\\", "/").replace(":", r"\:").replace("'", r"\'")
    result = f"ass='{escape(str(path.resolve()))}'"
    if fonts_dir:
        result += f":fontsdir='{escape(str(fonts_dir.resolve()))}'"
    return result


def render_preview(args: argparse.Namespace) -> None:
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("FFmpeg was not found on PATH; it is required only for preview")
    if args.preview_output.exists() and not args.overwrite:
        raise FileExistsError(f"preview exists (use --overwrite): {args.preview_output}")
    command = [ffmpeg, "-hide_banner", "-loglevel", "warning"]
    command += ["-y" if args.overwrite else "-n", "-ss", str(args.preview_start)]
    if args.preview_input.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp", ".bmp"}:
        command += ["-loop", "1", "-framerate", "30"]
    command += ["-i", str(args.preview_input), "-t", str(args.preview_duration)]
    command += ["-vf", _ffmpeg_filter(args.output, args.fonts_dir)]
    command += ["-c:v", "libx264", "-crf", "18", "-preset", "medium", "-c:a", "copy", str(args.preview_output)]
    LOGGER.info("Rendering preview to %s", args.preview_output)
    subprocess.run(command, check=True)


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    _validate_args(parser, args)
    logging.basicConfig(level=logging.DEBUG if args.verbose else logging.INFO, format="%(levelname)s: %(message)s")
    successes = failures = warning_count = 0

    if args.input:
        jobs = [(args.input, args.output, args.srt_output)]
    elif args.input_dir:
        files = sorted(args.input_dir.glob("*.lrc"), key=lambda p: p.name.casefold())
        jobs = [(path, args.output_dir / f"{path.stem}.ass", None) for path in files]
        if not files:
            LOGGER.warning("No .lrc files found in %s", args.input_dir)
    else:
        files = sorted(
            (path for path in args.album.rglob("*.lrc") if path.is_file()),
            key=lambda path: str(path.relative_to(args.album)).casefold(),
        )
        if args.output_dir:
            jobs = [
                (
                    path,
                    args.output_dir / path.relative_to(args.album).with_suffix(".ass"),
                    None,
                )
                for path in files
            ]
        else:
            jobs = [(path, path.with_suffix(".ass"), None) for path in files]
        if not files:
            LOGGER.warning("No .lrc files found recursively in album %s", args.album)

    for input_path, output_path, srt_output in jobs:
        try:
            events, warnings = convert_file(
                input_path, output_path, language=args.language, font=args.font,
                style_args=args, srt_output=srt_output,
            )
            for warning in warnings:
                LOGGER.warning("%s: %s", input_path, warning)
            warning_count += len(warnings)
            LOGGER.info("Converted %s -> %s (%d events)", input_path, output_path, len(events))
            successes += 1
        except (OSError, TypeError, ValueError) as exc:
            LOGGER.error("Failed %s: %s", input_path, exc)
            failures += 1

    if args.preview_input and failures == 0 and not args.dry_run:
        try:
            render_preview(args)
        except (OSError, RuntimeError, subprocess.CalledProcessError) as exc:
            LOGGER.error("Preview failed: %s", exc)
            failures += 1

    LOGGER.info(
        "Summary: total=%d successful=%d failed=%d warnings=%d",
        len(jobs), successes, failures, warning_count,
    )
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
