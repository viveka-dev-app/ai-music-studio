from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path
from typing import Any


def ffmpeg_available() -> bool:
    return bool(shutil.which("ffprobe") and shutil.which("ffmpeg"))


def validate_audio(path: Path, expected_duration: float | None = None) -> dict[str, Any]:
    report: dict[str, Any] = {"path": path.name, "valid": False, "warnings": []}
    if not path.is_file() or path.stat().st_size < 128:
        report["error"] = "File missing or empty"
        return report
    if not shutil.which("ffprobe"):
        report.update({"valid": True, "validation": "basic_only", "warnings": ["ffprobe unavailable"]})
        return report
    command = ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)]
    try:
        probe = json.loads(subprocess.run(command, capture_output=True, text=True, timeout=60, check=True).stdout)
    except (subprocess.SubprocessError, json.JSONDecodeError) as exc:
        report["error"] = f"ffprobe failed: {exc}"
        return report
    audio = next((s for s in probe.get("streams", []) if s.get("codec_type") == "audio"), None)
    if not audio:
        report["error"] = "No decodable audio stream"
        return report
    duration = float(probe.get("format", {}).get("duration") or audio.get("duration") or 0)
    report.update({
        "valid": True, "validation": "ffprobe", "duration_seconds": duration,
        "codec": audio.get("codec_name"), "sample_rate": int(audio["sample_rate"]) if audio.get("sample_rate") else None,
        "channels": audio.get("channels"), "bit_rate": int(probe.get("format", {}).get("bit_rate") or 0) or None,
    })
    if duration < 10:
        report["warnings"].append("Audio is unexpectedly short")
    if expected_duration and duration < expected_duration * 0.7:
        report["warnings"].append("Audio is more than 30% shorter than requested")
    if shutil.which("ffmpeg"):
        proc = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True, timeout=120, check=False)
        text = proc.stderr
        for key in ("mean_volume", "max_volume"):
            match = __import__("re").search(rf"{key}:\s*(-?[\d.]+) dB", text)
            if match:
                report[key + "_db"] = float(match.group(1))
        if report.get("max_volume_db", -1) >= -0.01:
            report["warnings"].append("Peak is at 0 dBFS; inspect for clipping")
        if report.get("mean_volume_db", 0) < -60:
            report["warnings"].append("Audio may be silent")
    return report

