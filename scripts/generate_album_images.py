"""Run the image-generation Codex prompt once for each song in an album.

Usage: python scripts/generate_album_images.py albums/my-album
"""

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

from ai_music_studio.media import existing_media


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_PROMPT = PROJECT_ROOT / "image-generation-prompt.md"
PLACEHOLDER = "[INSERT SONG DIRECTORY]"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("album", type=Path, help="Album folder containing direct song subfolders")
    parser.add_argument(
        "--prompt-file",
        type=Path,
        default=DEFAULT_PROMPT,
        help=f"Prompt template (default: {DEFAULT_PROMPT})",
    )
    args = parser.parse_args()

    album = args.album.resolve()
    if not album.is_dir():
        parser.error(f"Album directory does not exist: {album}")

    try:
        template = args.prompt_file.read_text(encoding="utf-8")
    except OSError as exc:
        parser.error(f"Cannot read prompt file: {exc}")
    if PLACEHOLDER not in template:
        parser.error(f"Prompt file must contain {PLACEHOLDER}")

    codex = shutil.which("codex")
    if codex is None:
        parser.error("codex executable was not found on PATH")

    songs = sorted(path for path in album.iterdir() if path.is_dir())
    if not songs:
        parser.error(f"Album has no direct song subfolders: {album}")

    for index, song in enumerate(songs, start=1):
        if all(existing_media(song / "images" / f"scene-{number:02}.png").is_file()
               for number in range(1, 25)):
            print(f"[{index}/{len(songs)}] Skipping {song.name}: all 24 images exist", flush=True)
            continue
        prompt = template.replace(PLACEHOLDER, str(song))
        print("============================================================================", flush=True)
        print(f"[{index}/{len(songs)}] Starting {song.name}", flush=True)
        try:
            # Sending the prompt via stdin avoids command-line length limits. No timeout:
            # an image-generation task may run for longer than 30 minutes.
            result = subprocess.run(
                [codex, "exec", "-C", str(PROJECT_ROOT), "-"],
                input=prompt,
                text=True,
                encoding="utf-8",
                check=False,
            )
        except KeyboardInterrupt:
            print(f"Interrupted while processing {song.name}", file=sys.stderr, flush=True)
            print("============================================================================", flush=True)
            return 130

        if result.returncode != 0:
            print(
                f"Codex failed for {song.name} (exit code {result.returncode}); stopping.",
                file=sys.stderr,
                flush=True,
            )
            print("============================================================================", flush=True)
            return result.returncode
        print(f"[{index}/{len(songs)}] Finished {song.name}", flush=True)
        print("============================================================================", flush=True)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
