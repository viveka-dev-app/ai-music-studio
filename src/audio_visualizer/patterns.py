"""Twenty distinct feature-driven geometries rendered on transparent PIL canvases."""

from __future__ import annotations

import math
import random

import numpy as np
from PIL import Image, ImageDraw

PATTERNS = {
    "spectrum_bars": "Rounded vertical band columns",
    "mirrored_bars": "Symmetric band columns",
    "radial_spectrum": "Circular frequency spokes",
    "spectral_wave": "Artistic spectral wave, not a time-domain waveform",
    "fluid_ribbons": "Layered flowing spectrum ribbons",
    "neon_wave": "Luminous parallel waves",
    "orbit_particles": "Energy-responsive orbital points",
    "pulse_ring": "Bass and beat responsive circle",
    "ripple": "Event-triggered expanding rings",
    "frequency_dots": "Individual frequency points",
    "spectrum_arc": "Frequency marks along an arc",
    "heartbeat": "Stylized transient pulse line, not physiological data",
    "geometric_pulse": "Concentric audio-reactive polygons",
    "audio_bloom": "Flower-like spectrum petals",
    "floating_particles": "Quiet atmospheric points",
    "aurora": "Soft layered atmospheric bands",
    "spiral": "Rotating frequency spiral",
    "frequency_rain": "Falling spectral streaks",
    "starburst": "Transient radial bursts",
    "minimal_line": "Subtle continuous spectral contour",
}


def render_pattern(name: str, size: tuple[int, int], features: dict, events: dict,
                   seconds: float, seed: int, colors: list[tuple[int, int, int]],
                   intensity: float = 0.65) -> Image.Image:
    """Render a pattern using absolute time so previews and FPS changes are reproducible."""
    if name not in PATTERNS:
        raise ValueError(f"Unknown pattern: {name}")
    w, h = size
    im = Image.new("RGBA", size)
    d = ImageDraw.Draw(im, "RGBA")
    spectrum = np.clip(np.asarray(features["spectrum"], dtype=float), 0, 1)
    n = len(spectrum)
    rms = float(np.clip(features["rms"], 0, 1))
    bass = float(np.clip(features["bass_energy"], 0, 1))
    onset = float(np.clip(features["onset_strength"], 0, 1))
    flux = float(np.clip(features["spectral_flux"], 0, 1))
    beat = float(np.clip(features["beat_pulse"], 0, 1))
    cx, cy = w / 2, h / 2
    scale = min(w, h)
    amp = intensity * (0.25 + 0.75 * rms)
    color = lambda i, a=200: (*colors[i % len(colors)], max(0, min(255, int(a))))
    width = max(1, round(scale / 130))
    rng = random.Random(seed)

    def line(points, i=0, thickness=width, alpha=200):
        if len(points) > 1:
            d.line(points, fill=color(i, alpha), width=max(1, thickness), joint="curve")

    def polar(angle, radius):
        return (cx + radius * math.cos(angle), cy + radius * math.sin(angle))

    if name in {"spectrum_bars", "mirrored_bars"}:
        bar_count = max(n, min(160, round(w / 12)))
        values = np.interp(
            np.linspace(0, n - 1, bar_count), np.arange(n), spectrum
        )
        gap = w / bar_count
        half_width = max(1, gap * .16)
        for i, v in enumerate(values):
            x = (i + .5) * gap
            length = max(2, (v ** .7) * h * intensity * (.35 + .65*rms) * (.42 if name == "mirrored_bars" else .72))
            y = cy if name == "mirrored_bars" else h * .9
            d.rounded_rectangle((x-half_width, y-length, x+half_width, y), radius=half_width, fill=color(i // max(1, bar_count // len(colors)), 210))
            if name == "mirrored_bars":
                d.rounded_rectangle((x-half_width, y, x+half_width, y+length), radius=half_width, fill=color(i // max(1, bar_count // len(colors)) + 1, 170))
    elif name == "radial_spectrum":
        base = scale * (.30 + .025 * bass + .015 * beat)
        d.ellipse((cx-base,cy-base,cx+base,cy+base), outline=color(1,100), width=max(1,width))
        inner=base*.83
        d.ellipse((cx-inner,cy-inner,cx+inner,cy+inner), outline=color(2,55), width=max(1,width))
        spokes=max(96,n*3)
        for j in range(spokes):
            position=j*n/spokes
            v=float(np.interp(position,np.arange(n+1),np.r_[spectrum,spectrum[0]]))
            a=2*math.pi*j/spokes-math.pi/2
            extension=scale*(.025+.15*(v**.7)*intensity*(.7+.3*rms))
            thickness=max(1,round(width*(1.25+.8*v)))
            line([polar(a,base+scale*.01),polar(a,base+extension)],j//(spokes//n),thickness,115+120*v)
    elif name in {"spectral_wave", "fluid_ribbons", "neon_wave", "aurora", "minimal_line"}:
        layers = {"spectral_wave": 1, "fluid_ribbons": 4, "neon_wave": 3, "aurora": 7, "minimal_line": 1}[name]
        for layer in range(layers):
            pts = []
            for j in range(max(48, n * 3)):
                u = j / (max(48, n * 3) - 1)
                v = float(np.interp(u * (n-1), np.arange(n), spectrum))
                phase = seconds * (.3 + .09 * layer) + u * math.pi * (2 + layer*.25)
                motion = math.sin(phase) * v * h * amp * (.5 if name == "minimal_line" else 1)
                y = cy + (layer-(layers-1)/2) * h * .07 + motion
                pts.append((u*w, y))
            line(pts, layer, max(1, width * (1 if name == "minimal_line" else 2)), 90 if name == "aurora" else 190)
    elif name == "orbit_particles":
        for i in range(72):
            a = 2*math.pi*i/72 + seconds*(.12+.2*bass)*(1 if i%2 else -1)
            r = scale*(.18 + .18*rng.random() + .08*bass)
            x,y = polar(a,r)
            rad = max(1,scale*.003*(1+3*rms))
            d.ellipse((x-rad,y-rad,x+rad,y+rad), fill=color(i, 90+130*rms))
    elif name == "pulse_ring":
        r = scale*(.25+.12*bass+.06*beat)
        d.ellipse((cx-r,cy-r,cx+r,cy+r), outline=color(0), width=width*2)
    elif name == "ripple":
        for t in (events["beats"] + events["onsets"])[-12:]:
            age = seconds - t
            if 0 <= age < 1.6:
                r = scale*(.08+age*.28)
                d.ellipse((cx-r,cy-r,cx+r,cy+r), outline=color(round(t*10), 180*(1-age/1.6)), width=width)
    elif name == "frequency_dots":
        for i,v in enumerate(spectrum):
            x=(i+.5)*w/n; y=h*(.8-.55*v*intensity)
            r=max(2,scale*.005*(1+v*3))
            d.ellipse((x-r,y-r,x+r,y+r), fill=color(i, 230))
    elif name == "spectrum_arc":
        for i,v in enumerate(spectrum):
            a=math.pi*(1+i/(n-1)); r=scale*.35
            line([polar(a,r),polar(a,r+v*scale*.2*intensity)],i,width*2)
    elif name == "heartbeat":
        pts=[]
        for j in range(101):
            u=j/100
            spike=math.exp(-((u-.5)/.035)**2)-.4*math.exp(-((u-.44)/.025)**2)
            pts.append((u*w,cy-spike*h*.35*max(onset,beat)))
        line(pts,0,width*2)
    elif name == "geometric_pulse":
        for sides in (3,5,7):
            r=scale*(.15+.06*sides/7+.12*bass*intensity)
            points=[polar(2*math.pi*i/sides+seconds*.1,r) for i in range(sides)]
            line(points+[points[0]],sides,width*2)
    elif name == "audio_bloom":
        for i,v in enumerate(spectrum):
            a=2*math.pi*i/n
            r=scale*(.15+.3*v*intensity)
            x,y=polar(a,r)
            pr=scale*.03*(.5+v)
            d.ellipse((x-pr,y-pr,x+pr,y+pr),outline=color(i,190),width=width)
    elif name == "floating_particles":
        for i in range(85):
            x=(rng.random()*w+seconds*(4+15*flux)*(i%3+1))%w
            y=(rng.random()*h-seconds*(2+8*rms)*(i%4+1))%h
            r=max(1,scale*.002*(1+rng.random()*2))
            d.ellipse((x-r,y-r,x+r,y+r),fill=color(i,60+100*rms))
    elif name == "spiral":
        points=[]
        for i in range(n*4):
            u=i/(n*4-1); a=u*math.pi*5+seconds*.35
            v=spectrum[min(n-1,int(u*n))]
            points.append(polar(a,scale*(.04+u*.39+.06*v*intensity)))
        line(points,0,width*2)
    elif name == "frequency_rain":
        for i,v in enumerate(spectrum):
            for j in range(3):
                x=(i+.5)*w/n; y=(j*h/3+seconds*(20+100*v*intensity))%h
                line([(x,y),(x,y+max(2,v*h*.09))],i,width)
    elif name == "starburst":
        event=max(onset,beat,flux)
        for i in range(24):
            a=2*math.pi*i/24
            r=scale*(.08+.3*event*intensity)
            line([polar(a,r*.5),polar(a,r)],i,width,180*event)
    return im
