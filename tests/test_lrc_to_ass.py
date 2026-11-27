from itertools import pairwise
from pathlib import Path

import pytest

import lrc_to_ass as converter

FIXTURES = Path(__file__).parent / "fixtures"


def test_standard_telugu_bom_and_metadata_are_preserved():
    result = converter.read_lrc(FIXTURES / "telugu.lrc")
    assert result.metadata["ti"] == "వీధిదీపం వెలిగేలోపు"
    assert [entry.start_ms for entry in result.entries] == [1200, 4350, 8006]
    assert result.entries[1].text == "కొత్త ఇంటి ఫారంలో"


def test_standard_english_and_repeated_lyrics():
    result = converter.read_lrc(FIXTURES / "english.lrc")
    assert len(result.entries) == 3
    assert result.entries[0].text == result.entries[2].text == "First line"
    assert converter.detect_language(result.entries) == "en"


@pytest.mark.parametrize(
    ("stamp", "expected"),
    [("00:01.2", 1200), ("00:01.23", 1230), ("00:01.234", 1234), ("01:02", 62000)],
)
def test_timestamp_precision(stamp, expected):
    assert converter.parse_lrc(f"[{stamp}]line").entries[0].start_ms == expected


def test_multiple_timestamps_and_chronological_sorting():
    result = converter.parse_lrc("[00:05.00][00:01.00]chorus\n[00:03.00]verse")
    assert [(e.start_ms, e.text) for e in result.entries] == [
        (1000, "chorus"), (3000, "verse"), (5000, "chorus")
    ]


@pytest.mark.parametrize(
    ("offset", "expected"), [(250, [1250, 2250]), (-500, [500, 1500])]
)
def test_positive_and_negative_offsets(offset, expected):
    parsed = converter.parse_lrc(f"[offset:{offset}]\n[00:01]one\n[00:02]two")
    assert [e.start_ms for e in parsed.entries] == expected


def test_negative_result_from_offset_is_clamped_with_warning():
    parsed = converter.parse_lrc("[offset:-2000]\n[00:01]one")
    assert parsed.entries[0].start_ms == 0
    assert "clamped" in parsed.warnings[0]


def test_empty_entries_and_lines_are_ignored():
    parsed = converter.parse_lrc("\n[00:01]\n[00:02]visible\n")
    assert [e.text for e in parsed.entries] == ["visible"]


def test_instrumental_gap_uses_maximum_duration():
    entries = converter.parse_lrc("[00:01]one\n[00:20]two").entries
    events = converter.compute_events(entries)
    assert events[0].end_ms == 6000
    assert events[1].end_ms == 24000


def test_close_lines_do_not_overlap_or_go_negative():
    entries = converter.parse_lrc("[00:01.000]one\n[00:01.050]two\n[00:01.050]duplicate").entries
    events = converter.compute_events(entries, gap_ms=100)
    assert all(event.end_ms > event.start_ms for event in events)
    assert all(a.end_ms <= b.start_ms for a, b in pairwise(events))


def test_final_duration_and_song_duration_cap():
    entries = converter.parse_lrc("[00:03]last").entries
    assert converter.compute_events(entries)[0].end_ms == 7000
    assert converter.compute_events(entries, song_duration_ms=5500)[0].end_ms == 5500


def test_malformed_input_produces_useful_warnings():
    parsed = converter.parse_lrc("plain lyric\n[00:99]bad\n[broken]")
    assert not parsed.entries
    assert len(parsed.warnings) == 3
    assert any("invalid seconds" in warning for warning in parsed.warnings)


def test_long_line_wraps_at_space_and_preserves_telugu_text():
    text = "ఇది చాలా పొడవైన తెలుగు పాట పంక్తి " * 3
    escaped = converter.escape_ass_text(text, max_characters=30)
    assert escaped.count(r"\N") == 1
    assert escaped.replace(r"\N", " ") == " ".join(text.split())


def test_ass_output_sections_style_escaping_and_safe_fades():
    events = [converter.SubtitleEvent(1000, 1100, r"literal {word}\path")]
    ass = converter.render_ass(events, converter.StyleOptions("Noto Sans Telugu"))
    assert "[Script Info]" in ass and "[V4+ Styles]" in ass and "[Events]" in ass
    assert "PlayResX: 1920" in ass
    assert r"{\fad(50,50)}" in ass
    assert r"\{word\}" in ass
    assert "Dialogue: 0,0:00:01.00,0:00:01.10" in ass


def test_valid_srt_uses_same_event_times_and_plain_text():
    event = converter.SubtitleEvent(1234, 5678, "తెలుగు {plain}")
    srt = converter.render_srt([event])
    assert "00:00:01,234 --> 00:00:05,678" in srt
    assert "తెలుగు {plain}" in srt
    assert "Dialogue:" not in srt


def test_invalid_utf8_is_reported(tmp_path):
    path = tmp_path / "bad.lrc"
    path.write_bytes(b"\xff\xfe")
    with pytest.raises(ValueError, match="not valid UTF-8"):
        converter.read_lrc(path)


def test_cli_writes_ass_and_srt_with_unicode_filename(tmp_path):
    source = tmp_path / "పాట lyrics.lrc"
    source.write_text("[00:01]నా పాట", encoding="utf-8")
    ass = tmp_path / "పాట.ass"
    srt = tmp_path / "పాట.srt"
    result = converter.main([
        "--input", str(source), "--output", str(ass), "--srt-output", str(srt),
        "--overwrite",
    ])
    assert result == 0
    assert "నా పాట" in ass.read_text(encoding="utf-8")
    assert "నా పాట" in srt.read_text(encoding="utf-8")


def test_batch_preserves_stems(tmp_path):
    source_dir, output_dir = tmp_path / "songs", tmp_path / "subs"
    source_dir.mkdir()
    (source_dir / "a.lrc").write_text("[00:01]hello", encoding="utf-8")
    (source_dir / "బి.lrc").write_text("[00:02]నమస్కారం", encoding="utf-8")
    result = converter.main([
        "--input-dir", str(source_dir), "--output-dir", str(output_dir), "--overwrite"
    ])
    assert result == 0
    assert {p.name for p in output_dir.glob("*.ass")} == {"a.ass", "బి.ass"}


def test_album_mode_recursively_writes_ass_beside_each_lrc(tmp_path):
    album = tmp_path / "album"
    first = album / "01-first" / "output"
    second = album / "02-second" / "output"
    first.mkdir(parents=True)
    second.mkdir(parents=True)
    (first / "మొదటి పాట.lrc").write_text("[00:01]మొదటి పాట", encoding="utf-8")
    (second / "Second Song.lrc").write_text("[00:02]Second song", encoding="utf-8")

    result = converter.main(["--album", str(album), "--overwrite"])

    assert result == 0
    assert (first / "మొదటి పాట.ass").is_file()
    assert (second / "Second Song.ass").is_file()


def test_album_mode_can_preserve_structure_under_output_dir(tmp_path):
    album = tmp_path / "album"
    lyrics_dir = album / "track" / "output"
    lyrics_dir.mkdir(parents=True)
    (lyrics_dir / "song.lrc").write_text("[00:01]song", encoding="utf-8")
    destination = tmp_path / "rendered"

    result = converter.main([
        "--album", str(album), "--output-dir", str(destination), "--overwrite"
    ])

    assert result == 0
    assert (destination / "track" / "output" / "song.ass").is_file()


def test_album_dry_run_accepts_existing_ass_without_replacing_it(tmp_path):
    album = tmp_path / "album"
    album.mkdir()
    (album / "song.lrc").write_text("[00:01]song", encoding="utf-8")
    ass = album / "song.ass"
    ass.write_text("existing", encoding="utf-8")

    result = converter.main(["--album", str(album), "--dry-run"])

    assert result == 0
    assert ass.read_text(encoding="utf-8") == "existing"
