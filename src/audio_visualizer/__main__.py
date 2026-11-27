"""Command line entry point for audio-reactive rendering."""

import argparse
import sys
from pathlib import Path

from PIL import Image, ImageDraw

from .config import PRESETS, VisualizerConfig
from .engine import VisualizerEngine
from .patterns import PATTERNS


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--list-patterns",action="store_true")
    parser.add_argument("--list-presets",action="store_true")
    parser.add_argument("--features",type=Path)
    parser.add_argument("--config",type=Path)
    parser.add_argument("--pattern",choices=PATTERNS)
    parser.add_argument("--preset",choices=PRESETS)
    parser.add_argument("--output",type=Path)
    parser.add_argument("--output-mode",choices=("overlay","composite","frames"))
    parser.add_argument("--background",type=Path)
    parser.add_argument("--audio",type=Path)
    parser.add_argument("--subtitles",type=Path)
    parser.add_argument("--fps",type=int)
    parser.add_argument("--width",type=int)
    parser.add_argument("--height",type=int)
    parser.add_argument("--start",type=float,default=0)
    parser.add_argument("--duration",type=float)
    parser.add_argument("--showcase",action="store_true")
    parser.add_argument("--duration-per-pattern",type=float,default=5)
    parser.add_argument("--timeline-output",type=Path)
    args=parser.parse_args(argv)
    if args.list_patterns:
        for key,description in PATTERNS.items():
            print(f"{key}: {description}")
        return 0
    if args.list_presets:
        for key in PRESETS:
            print(key)
        return 0
    if not args.features or not args.output:
        parser.error("--features and --output are required")
    try:
        c=VisualizerConfig.from_json(args.config) if args.config else VisualizerConfig()
        for key in ("pattern","preset","fps","width","height"):
            value=getattr(args,key)
            if value is not None:
                setattr(c,key,value)
        if args.pattern:
            c.mode="fixed"
        c.validate()
        engine=VisualizerEngine(c)
        engine.load_features(args.features)
        if args.timeline_output:
            engine.export_timeline(args.timeline_output)
        if args.showcase:
            directory=args.output
            directory.mkdir(parents=True,exist_ok=True)
            tiles=[]
            for name in PATTERNS:
                c.pattern=name;c.mode="fixed";engine.segments=engine.build_timeline()
                target=directory/name
                engine.render(output=target,start=args.start,duration=args.duration_per_pattern,output_mode="frames")
                thumbnail=engine.frame(args.start+min(args.duration_per_pattern/2,engine.timeline.duration-args.start)).convert("RGB")
                thumbnail.thumbnail((320,180))
                tiles.append((name,thumbnail))
            sheet=Image.new("RGB",(320*4,215*5),(15,15,20));draw=ImageDraw.Draw(sheet)
            for i,(name,img) in enumerate(tiles):
                x=(i%4)*320;y=(i//4)*215
                sheet.paste(img,(x,y));draw.text((x+8,y+184),name,fill="white")
            sheet.save(directory/"contact_sheet.jpg")
        else:
            engine.render(output=args.output,background=args.background,audio=args.audio,
                          subtitles=args.subtitles,start=args.start,duration=args.duration,
                          output_mode=args.output_mode)
        return 0
    except (OSError,ValueError,RuntimeError) as exc:
        print(f"ERROR: {exc}",file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
