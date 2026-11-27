import json
from pathlib import Path

from ai_music_studio.video import (
    VideoOptions,
    _ass_for_audio,
    _audio_files,
    _filter_graph,
    _scene_assets,
    generate_video,
)


def test_storyboard_prefers_scene_clip_and_preserves_timing(tmp_path: Path) -> None:
    images = tmp_path / "images"
    clips = images / "videos"
    clips.mkdir(parents=True)
    (images / "scene-01.png").touch()
    (clips / "scene-01.mp4").touch()
    (images / "scene-02.png").touch()
    (tmp_path / "storyboard.json").write_text(
        json.dumps({"scenes": [
            {"number": 1, "start_seconds": 0, "end_seconds": 5,
             "camera_movement": "slow lateral track"},
            {"number": 2, "start_seconds": 5, "end_seconds": 12},
        ]}), encoding="utf-8",
    )

    scenes = _scene_assets(tmp_path, 12)

    assert [scene.duration for scene in scenes] == [5, 7]
    assert scenes[0].path == clips / "scene-01.mp4"
    assert scenes[0].is_video
    assert scenes[0].camera_movement == "slow lateral track"
    assert scenes[1].path == images / "scene-02.png"


def test_without_storyboard_sorts_by_scene_number_across_directories(tmp_path: Path) -> None:
    images = tmp_path / "images"
    clips = images / "videos"
    clips.mkdir(parents=True)
    (images / "scene-01.png").touch()
    (clips / "scene-01.mp4").touch()
    (images / "scene-02.png").touch()

    scenes = _scene_assets(tmp_path, 20)

    assert [scene.path.stem for scene in scenes] == ["scene-01", "scene-02"]
    assert scenes[0].is_video
    assert [scene.duration for scene in scenes] == [10, 10]


def test_ass_is_optional_and_prefers_audio_stem(tmp_path: Path) -> None:
    output = tmp_path / "output"
    output.mkdir()
    audio = output / "track.wav"
    audio.touch()
    assert _ass_for_audio(tmp_path, audio) is None
    other = output / "other.ass"
    other.touch()
    assert _ass_for_audio(tmp_path, audio) == other
    matching = output / "track.ass"
    matching.touch()
    assert _ass_for_audio(tmp_path, audio) == matching


def test_audio_selection_finds_nonnamed_master(tmp_path: Path) -> None:
    output = tmp_path / "output"
    output.mkdir()
    master = output / "వీధిదీపం వెలిగేలోపు.wav"
    master.touch()
    assert _audio_files(tmp_path) == [master]


def test_graph_burns_ass_after_timed_scene_transitions(tmp_path: Path) -> None:
    ass = tmp_path / "lyrics.ass"
    graph = _filter_graph(
        2, 6, VideoOptions(), durations=[5, 7], video_inputs=[True, False], ass=ass
    )
    assert "trim=duration=6.000000" in graph
    assert "offset=5.000000" in graph
    assert "[vout]ass=" in graph
    assert graph.endswith("[vsub]")


def test_one_pass_command_maps_storyboard_clips_ass_and_audio(
    tmp_path: Path, monkeypatch
) -> None:
    images = tmp_path / "images"
    output = tmp_path / "output"
    images.mkdir()
    output.mkdir()
    (images / "scene-01.mp4").touch()
    (images / "scene-02.png").touch()
    audio = output / "track.wav"
    audio.touch()
    (output / "track.ass").write_text("[Script Info]\n", encoding="utf-8")
    (tmp_path / "storyboard.json").write_text(
        json.dumps({"scenes": [
            {"number": 1, "start_seconds": 0, "end_seconds": 5},
            {"number": 2, "start_seconds": 5, "end_seconds": 12},
        ]}), encoding="utf-8",
    )
    monkeypatch.setattr("ai_music_studio.video._audio_duration", lambda _: 12.0)
    monkeypatch.setattr("ai_music_studio.video._executable", lambda _: "ffmpeg")
    captured = []

    def fake_run(command, **_kwargs):
        captured.extend(command)
        Path(command[-1]).write_bytes(b"video")

    monkeypatch.setattr("ai_music_studio.video.subprocess.run", fake_run)

    result = generate_video(tmp_path, audio=audio)

    assert result.is_file()
    assert captured.count("-i") == 3
    assert "-stream_loop" in captured
    assert "[vsub]" in captured
    graph = captured[captured.index("-filter_complex") + 1]
    assert "offset=5.000000" in graph
    assert "ass=" in graph
