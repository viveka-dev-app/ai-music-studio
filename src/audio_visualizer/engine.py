"""Frame scheduling, alpha composition, selection, and output."""

from __future__ import annotations

import json
import math
import shutil
import subprocess
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from audio_analysis.loader import load_features

from .config import PRESETS, VisualizerConfig
from .patterns import PATTERNS, render_pattern
from .timeline import FeatureTimeline


class VisualizerEngine:
    def __init__(self, config: VisualizerConfig):
        config.validate()
        self.config = config
        self.timeline: FeatureTimeline | None = None
        self.segments: list[dict] = []

    def load_features(self, path: str | Path) -> None:
        self.timeline = FeatureTimeline(load_features(path))
        self.segments = self.build_timeline()

    def build_timeline(self) -> list[dict]:
        if self.timeline is None:
            raise ValueError("Load features first")
        c, tl = self.config, self.timeline
        if c.mode == "fixed":
            return [{"start": 0.0, "end": tl.duration, "pattern": c.pattern}]
        if c.mode == "sequence":
            segments = sorted(c.segments, key=lambda s: s["start"])
            if not segments or abs(segments[0]["start"]) > 1e-6 or abs(segments[-1]["end"]-tl.duration) > 1e-3:
                raise ValueError("Sequence must cover the complete song")
            for a,b in zip(segments, segments[1:]):
                if abs(a["end"]-b["start"]) > 1e-3:
                    raise ValueError("Sequence has a gap or overlap")
            if any(s["pattern"] not in PATTERNS or s["end"] <= s["start"] for s in segments):
                raise ValueError("Invalid sequence segment")
            return segments
        allowed = c.allowed_patterns or list(PRESETS[c.preset])
        if c.mode == "hybrid":
            allowed = allowed[:min(3, len(allowed))]
        step = max(c.minimum_pattern_seconds, 30)
        boundaries = [0.0]
        while boundaries[-1] + step + c.minimum_pattern_seconds < tl.duration:
            proposed = boundaries[-1] + step
            aligned = tl.nearest_beat(proposed)
            boundaries.append(aligned if aligned-boundaries[-1] >= c.minimum_pattern_seconds else proposed)
        boundaries.append(tl.duration)
        result=[]
        for i,(start,end) in enumerate(zip(boundaries,boundaries[1:])):
            sample = tl.at((start+end)/2)
            energy = float(sample["rms"])
            if energy < .08:
                preferred = "minimal_line"
            elif float(sample["bass_energy"]) > .55:
                preferred = "radial_spectrum"
            elif float(sample["spectral_flux"]) > .4:
                preferred = "mirrored_bars"
            else:
                preferred = allowed[i % len(allowed)]
            pattern = preferred if preferred in allowed else allowed[i % len(allowed)]
            if result and pattern == result[-1]["pattern"] and len(allowed)>1:
                pattern = allowed[(allowed.index(pattern)+1)%len(allowed)]
            result.append({"start":start,"end":end,"pattern":pattern})
        return result

    def export_timeline(self, path: str | Path) -> None:
        Path(path).write_text(json.dumps({"segments": self.segments}, indent=2), encoding="utf-8")

    def _box(self, pattern: str | None = None) -> tuple[int,int,int,int]:
        c=self.config; w,h=c.width,c.height
        bw=round(w*c.width_ratio); bh=round(h*c.height_ratio); m=round(min(w,h)*c.margin_ratio)
        if pattern in {"spectrum_bars", "mirrored_bars"} and c.position == "bottom_center" and c.width_ratio == .65:
            bw=round(w*.9)
            if c.height_ratio == .18:
                bh=round(h*.26)
        if pattern in {"radial_spectrum", "pulse_ring", "audio_bloom", "orbit_particles", "spiral", "geometric_pulse", "starburst", "ripple"} and c.position == "bottom_center":
            side=round(min(w, h)*(.405 if pattern == "radial_spectrum" else .72))
            bw=bh=side
            x=(w-side)//2
            y=(h-side-round(h*.10) if pattern in {"starburst", "ripple"}
               else h-side-m if pattern == "radial_spectrum"
               else max(m, round(h*.43-side/2)))
            return x,y,bw,bh
        x={"bottom_center":(w-bw)//2,"top_center":(w-bw)//2,"center":(w-bw)//2,
           "bottom_left":m,"bottom_right":w-bw-m,"left_edge":m,"right_edge":w-bw-m}[c.position]
        y={"bottom_center":h-bh-m,"top_center":m,"center":(h-bh)//2,
           "bottom_left":h-bh-m,"bottom_right":h-bh-m,"left_edge":(h-bh)//2,"right_edge":(h-bh)//2}[c.position]
        if pattern in {"spectrum_bars", "mirrored_bars"} and c.position == "bottom_center":
            y=h-bh-round(h*.10)
            return x,y,bw,bh
        if c.subtitle_exclusion:
            ex,ey,ew,eh=c.subtitle_exclusion
            zone=(ex*w,ey*h,(ex+ew)*w,(ey+eh)*h)
            if x < zone[2] and x+bw > zone[0] and y < zone[3] and y+bh > zone[1]:
                y=max(m,round(zone[1]-bh-m))
        return x,y,bw,bh

    def frame(self, seconds: float) -> Image.Image:
        if self.timeline is None:
            raise ValueError("Load features first")
        c=self.config; tl=self.timeline
        seconds=max(0,min(seconds,tl.duration))
        features=tl.at(seconds)
        events={"beats":tl.beats[max(0, np.searchsorted(tl.beats,seconds-2)):np.searchsorted(tl.beats,seconds+1)],
                "onsets":tl.onsets[max(0,np.searchsorted(tl.onsets,seconds-2)):np.searchsorted(tl.onsets,seconds+1)]}
        colors=[tuple(bytes.fromhex(color[1:])) for color in c.colors]
        active=next((i for i,s in enumerate(self.segments) if s["start"]<=seconds<s["end"]),len(self.segments)-1)
        segment=self.segments[active]
        x,y,w,h=self._box(segment["pattern"])
        # Draw circular geometry above output resolution to keep diagonals smooth.
        smooth=2 if segment["pattern"] in {"radial_spectrum", "pulse_ring", "audio_bloom", "orbit_particles", "spiral", "geometric_pulse", "starburst", "ripple"} else 1
        foreground=render_pattern(segment["pattern"],(w*smooth,h*smooth),features,events,seconds,c.seed,colors,c.intensity*c.sensitivity)
        if smooth>1:
            foreground=foreground.resize((w,h),Image.Resampling.LANCZOS)
        if active and c.transition_seconds and seconds<segment["start"]+c.transition_seconds:
            previous=self.segments[active-1]
            outgoing=render_pattern(previous["pattern"],(w,h),features,events,seconds,c.seed,colors,c.intensity*c.sensitivity)
            amount=(seconds-segment["start"])/c.transition_seconds
            foreground=Image.blend(outgoing,foreground,max(0,min(1,amount)))
        if segment["pattern"] == "radial_spectrum":
            glow=foreground.filter(ImageFilter.GaussianBlur(max(2,round(min(w,h)*.025))))
            glow.putalpha(glow.getchannel("A").point(lambda value: round(value*.48)))
            glow.alpha_composite(foreground)
            foreground=glow
        alpha=foreground.getchannel("A").point(lambda value: round(value*c.opacity))
        foreground.putalpha(alpha)
        canvas=Image.new("RGBA",(c.width,c.height))
        canvas.alpha_composite(foreground,(x,y))
        return canvas

    def render(self, *, output: str | Path, background: str | Path | None = None,
               audio: str | Path | None = None, subtitles: str | Path | None = None,
               start: float = 0, duration: float | None = None,
               output_mode: str | None = None) -> Path:
        if self.timeline is None:
            raise ValueError("Load features first")
        c=self.config; output=Path(output)
        if not 0 <= start < self.timeline.duration:
            raise ValueError("Start is outside the song")
        duration=min(duration or self.timeline.duration-start,self.timeline.duration-start)
        if duration <= 0:
            raise ValueError("Duration must be positive")
        mode=output_mode or ("composite" if background else "overlay")
        if mode == "frames":
            output.mkdir(parents=True,exist_ok=True)
            for i in range(math.ceil(duration*c.fps)):
                self.frame(start+i/c.fps).save(output/f"frame-{i:06}.png")
            return output
        ffmpeg=shutil.which("ffmpeg")
        if not ffmpeg:
            raise RuntimeError("FFmpeg is required for video output; use --output-mode frames for PNGs")
        if mode == "overlay" and output.suffix.lower() != ".mov":
            raise ValueError("Transparent overlay output requires .mov (ProRes 4444)")
        if mode == "composite" and background is None:
            raise ValueError("Composite mode requires a background")
        output.parent.mkdir(parents=True,exist_ok=True)
        command=[ffmpeg,"-hide_banner","-loglevel","error","-y","-f","rawvideo","-pixel_format","rgba",
                 "-video_size",f"{c.width}x{c.height}","-framerate",str(c.fps),"-i","pipe:0"]
        if background:
            command += ["-stream_loop","-1","-i",str(background)]
        if audio:
            command += ["-i",str(audio)]
        if mode == "overlay":
            command += ["-c:v","prores_ks","-profile:v","4","-pix_fmt","yuva444p10le"]
        else:
            graph=f"[1:v]scale={c.width}:{c.height}:force_original_aspect_ratio=increase,crop={c.width}:{c.height}[bg];[bg][0:v]overlay=shortest=1:format=auto"
            graph += "[v]"
            if subtitles:
                from ai_music_studio.video import _ass_filter_path
                graph += f";[v]ass='{_ass_filter_path(Path(subtitles))}'[sub]"
            command += ["-filter_complex",graph,"-map","[sub]" if subtitles else "[v]", "-c:v","libx264","-crf","18","-preset","medium","-pix_fmt","yuv420p"]
            if audio:
                command += ["-map",f"{2 if background else 1}:a:0","-c:a","aac","-b:a","320k"]
        command += ["-t",f"{duration:.6f}",str(output)]
        process=subprocess.Popen(command,stdin=subprocess.PIPE,stderr=subprocess.PIPE)
        try:
            for i in range(math.ceil(duration*c.fps)):
                process.stdin.write(self.frame(start+i/c.fps).tobytes())
            process.stdin.close()
            error=process.stderr.read().decode("utf-8",errors="replace")
            if process.wait()!=0:
                raise RuntimeError(f"FFmpeg failed: {error[-2000:]}")
        except (BrokenPipeError,OSError,RuntimeError):
            process.kill();process.wait();output.unlink(missing_ok=True)
            raise
        finally:
            process.stderr.close()
        return output
