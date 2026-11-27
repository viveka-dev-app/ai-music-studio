# AI Music Studio

## Local media layout

Large audio, video, and image files live in the ignored `media/` folder. Their
original project paths are preserved beneath it. For example,
`albums/my-album/my-song/output/song.wav` is stored at
`media/albums/my-album/my-song/output/song.wav`. Album generation, video rendering,
visual planning, and YouTube uploads resolve these assets from `media/` automatically.
Manifests, lyrics, storyboards, subtitles, and other small text files remain in
their original album folders. Back up `media/` separately; it is not pushed to Git.


A reproducible, sequential production pipeline for the ACE-Step 1.5 REST API. It submits asynchronous `/release_task` jobs, polls `/query_result`, downloads every generated variation from `/v1/audio`, saves atomic audio outputs and metadata/quality sidecars, and supports resumable albums.

The checked-in legacy scripts no longer contain credentials. If the exposed password was real, rotate it on RunPod immediately.

## Windows setup

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
Copy-Item .env.example .env
```

Edit `.env` and set `ACE_STEP_PASSWORD` and/or `ACE_STEP_API_KEY`. Never commit `.env`. If both Basic auth and API-key auth are configured, both are sent. Credentials are redacted from diagnostics.

Install FFmpeg for decoding, duration, codec, peak and silence checks: `winget install Gyan.FFmpeg`. Open a new terminal and verify `ffmpeg -version`. Without it, generation works but validation is marked `basic_only`.

## Diagnose and inspect

```powershell
python -m ai_music_studio doctor
python -m ai_music_studio inspect-api
```

`inspect-api` saves a sanitized schema below `logs/`. Run it after deployment changes. The app never guesses checkpoint names; unavailable model fields are `unknown`. Obtain exact checkpoint names/revisions from RunPod startup logs or a safe server-side metadata endpoint.

## Generate one song

For a standalone song, create a YAML file using the fields documented in
`albums/tholi-vaanalo/nee-navve-na-lokam/metadata.json`, plus `lyrics` and `style`, then run:

```powershell
python -m ai_music_studio generate --config song.yaml
```

Existing outputs are protected. Use `--force` only to intentionally overwrite. Requested values and server-returned seed/details are stored separately in each metadata sidecar.

## Generate or resume an album

```powershell
python -m ai_music_studio album generate albums/tholi-vaanalo/album.yaml
python -m ai_music_studio album resume albums/tholi-vaanalo/album.yaml
```

Songs run sequentially. Completed songs are skipped on resume. Ambiguous connection loss is recorded as `unknown` and not automatically retried; inspect the server before deliberately using `--force`. Other failures are tracked independently and later songs continue.

```text
albums/tholi-vaanalo/
  album.yaml
  album_manifest.json
  nee-navve-na-lokam/
    lyrics.txt
    style.txt
    metadata.json
    images/
      01.png
      02.png
      03.png
      04.png
    output/
      song.wav
      video.mp4
      generation.json
  album_report.json
```

`song.wav` and `generation.json` are created by music generation. The `images` directory is
reserved for artwork. Create `video.mp4` from the numbered PNG images and the master WAV with:

```powershell
python -m ai_music_studio video albums/tholi-vaanalo/nee-navve-na-lokam
```

To render every song listed in an album's `album.yaml` or `album.json`, pass the album directory:

```powershell
python -m ai_music_studio video albums/repati-ki-chirunama
python -m ai_music_studio video albums/small-revolutions
```

Songs run in manifest order. Each song renders all available audio variations;
existing videos are skipped unless `--force` is given. If one song fails, the
remaining songs continue, and the command exits with status 2 after reporting
the failed song directories. `--audio` and `--output` are for single-song runs.

The video command needs only the song folder. It selects an `approved.wav` master when
present, or audio files in `output/`, and creates a matching MP4 for each. A lone
non-`song*.wav` master produces `output/video.mp4`; `song_01.wav` produces
`video_01.mp4`. Matching `scene-01.mp4` clips in `images/` or `images/videos/`
take precedence over `scene-01.png` stills; missing clips use the stills. If
`storyboard.json` exists, its ordered scene times set the cuts. Otherwise, scenes
share the audio duration evenly. A same-name `.ass` in `output/` is burned into
the video; a single other ASS file is used as a fallback. With no ASS, the video
has no burned subtitles. The render adds gentle motion to stills, one-second
dissolves, and writes H.264/AAC at 1080p in one pass.
Existing videos are skipped; use `--force` to replace them.
`--width`, `--height`, `--fps`, and `--transition` customize the render. FFmpeg and FFprobe must
be available on `PATH`.

## Cinematic image storyboards

The visual workflow lives in `python -m ai_music_studio.visuals`. It reads UTF-8
lyrics and the sole WAV in a song's `output/` directory (or `approved.wav` in the
song directory). An LRC file, when present, helps align the 24 scenes. `plan`
uses a text model to create `visual-concept.json` and `storyboard.json`; the
supplied `01-veedhideepam-veligelopu` track already has a reviewed plan.

When Codex's built-in image generation tool is available in a session, it can
generate and save the planned frames without an API key. That tool is separate
from the reusable Python CLI. The CLI's `generate` command uses an Images API
endpoint and therefore needs a provider key. After built-in generation, run
`python -m ai_music_studio.visuals review SONG_DIR` to rebuild the contact sheet
and file-level quality report.

Set `OPENAI_API_KEY` in your environment, then explicitly allow paid calls and
specify conservative cost estimates in USD. The estimates are user supplied;
check your provider's current price before running. Planning and images have
separate caps. No command contacts the API without `--execute`.

```powershell
python -m ai_music_studio.visuals plan SONG_DIR --model gpt-4.1 --planning-estimate 0.20 --planning-budget 0.20 --execute
python -m ai_music_studio.visuals generate SONG_DIR --model gpt-image-2 --quality high --size 1536x864 --unit-estimate 0.20 --budget 5.00 --execute
python -m ai_music_studio.visuals generate SONG_DIR --scene 7 --unit-estimate 0.20 --budget 5.00 --execute
python -m ai_music_studio.visuals review SONG_DIR
```

The generator resumes from `images/scene-01.png` through `scene-24.png`, records
each attempted request and its estimated spend in `generation-manifest.json`,
and stops at the cap. `review` writes `quality-report.json` and, once images
exist, `contact-sheet.jpg`. Automated checks cover file integrity, dimensions,
aspect ratio and exact duplicates. Lyric fit, anatomy, continuity and unwanted
text still require visual review. The image provider has no reference-image
conditioning in this workflow, so repeated identity descriptions help but do
not guarantee matching faces. To regenerate a weak scene, move its PNG aside
and rerun `generate --scene N`; keep the original until the replacement passes
review. The video command accepts `--audio path/to/master.wav` for songs whose
master file is not named `song.wav`.

## Upload and schedule selected videos on YouTube

Install the optional YouTube dependencies and download an OAuth desktop-app client secrets JSON
from Google Cloud. Select songs in `album.yaml` or `album.json` with `youtube.selected: true` on
each song or track. The optional album-level `youtube` block supplies shared metadata, publish
time, IANA timezone, and `contains_synthetic_media` (true by default for this AI music project).
Each song can override `title`, `description`, `tags`, `category_id`, `made_for_kids`, `video`,
`thumbnail`, `caption`, `language`, and `contains_synthetic_media`. A `thumbnail.png` in the song
folder and a single `.srt` in its `output` folder are picked up automatically. Captions require
an album or song language code. The uploader needs both YouTube upload and force-ssl OAuth scopes;
an older token will trigger a new authorization. Every live upload requires `youtube.channel`
in the album manifest or `--channel-id` with a `UC...` ID or `@handle`. The uploader resolves
the handle and checks the OAuth-bound channel before sending a video. Use `--reauthorize` to
choose the channel again when a saved token points to another channel.

Inspect the saved OAuth channel without uploading:

```powershell
python -m ai_music_studio youtube-channel --expected "@KathaRaaga" `
  --client-secrets client_secret.json --token-file .youtube-token-katharaaga.json
```

Add `--reauthorize` to this command if the saved token belongs to the wrong channel. Use a
separate token file for each channel. On a Google account that **owns** multiple YouTube channels,
you may also need to set the intended channel as the default before authorizing again. Confirm the
returned channel ID before uploading.

An optional album-level `youtube.playlist` block sets `title`, `description`, and
`privacy_status` (`public`, `unlisted`, or `private`). The uploader creates one playlist on the
verified channel, saves its ID in `youtube_uploads.json`, and adds each video after upload. A
rerun can add videos uploaded before the playlist was configured without reuploading them.
If a recorded video was deleted from YouTube, the uploader archives its old record and uploads
that song again to the verified channel and saved album playlist.

```powershell
python -m pip install -e ".[youtube]"
python -m ai_music_studio youtube albums/tholi-vaanalo/album.yaml `
  --start-date 2026-12-01 --client-secrets client_secret.json --dry-run
python -m ai_music_studio youtube albums/tholi-vaanalo/album.yaml `
  --start-date 2026-12-01 --client-secrets client_secret.json
```

Selected songs are processed in manifest order. The first becomes public on December 1, followed
by December 3, December 5, and so on, at `youtube.publish_time`. `--days-gap` sets the number of
days between publication dates: the default is 2, while `--days-gap 4` gives December 1, 5, 9,
and so on. Use the same gap for the dry run and actual upload. YouTube requires scheduled uploads
to be private initially; `publishAt` makes them public automatically. The first authorization opens
a browser and stores a refresh token in `.youtube-token.json`; set `YOUTUBE_TOKEN_FILE` to change
that location. Successful uploads and their verified channel IDs are recorded incrementally in
`youtube_uploads.json`. Rerunning
the same plan skips recorded videos and retries missing thumbnails or captions. A changed title,
file, or schedule for a recorded song stops the run for review. Use `--dry-run` to inspect the full
plan. Keep the upload record until the release is complete; it prevents duplicate uploads. Older
records without a verified channel ID must be reviewed before a rerun.

Telugu titles remain in metadata; paths use Windows-safe ASCII slugs. Original server formats are preserved. The pipeline does not claim MP3 is lossless and does not normalize, trim or alter audio unless explicitly configured.

```powershell
python -m ai_music_studio validate output\tholi-vaanalo
```

## Tests

```powershell
python -m pytest
python -m ruff check src tests
```

Normal tests mock API behavior and require no GPU. Real generation is intentionally opt-in because it consumes GPU time and ambiguous retries can duplicate songs. Configure `.env`, run `doctor`, then generate the sample song for a smoke test.

## Troubleshooting

- **401/403:** verify credentials and run `doctor`; rotate credentials previously stored in source.
- **Endpoint unavailable:** confirm the RunPod pod and exposed port 8001; proxy URLs may change.
- **Task remains processing:** inspect the RunPod logs. REST statuses are `0` (processing), `1` (succeeded), and `2` (failed).
- **Timeout/disconnect:** the job becomes `unknown`; check the UI/server outputs before retrying.
- **No audio:** inspect the sanitized response. The API's JSON-encoded `result` list must contain a `file` URL for each generated variation.
- **Quality warning:** inspect the JSON and listen manually. Checks flag issues without silently modifying music.
- **Unknown model:** this is deliberate when the public API provides no reliable identity.

Connection construction is retried with exponential backoff. Generation submission is never blindly retried.

## LRC to ASS subtitle converter

`lrc_to_ass.py` converts Suno line-timed LRC files to UTF-8 ASS v4+ subtitles. It
uses only the Python standard library; FFmpeg is optional and is invoked only by
preview mode. Python 3.11 or newer is required.

Install the development tools and view every option:

```powershell
python -m pip install -e ".[dev]"
python lrc_to_ass.py --help
```

No additional `requirements.txt` is needed. A single Telugu conversion and an
English conversion with matching plain-text SRT output look like this:

```powershell
python lrc_to_ass.py --input "lyrics.lrc" --output "lyrics.ass" --language te --font "Noto Sans Telugu" --font-size 54 --max-duration 5 --margin-v 110
python lrc_to_ass.py --input "english.lrc" --output "english.ass" --language en --srt-output "english.srt"
```

Use `--overwrite` to replace an output, `--dry-run` to validate without writing,
and `--verbose` for diagnostic logging. Timing can be tuned with
`--max-duration`, `--gap`, `--final-duration`, and `--song-duration`. Style
options include `--font`, `--font-size`, `--color`, `--outline`, `--shadow`,
`--margin-v`, `--margin-h`, `--fade-in`, `--fade-out`, and `--resolution`.
Colors accept `#RRGGBB` or ASS `&HAABBGGRR&` notation.

For a directory, original stems (including Telugu characters and spaces) are
preserved:

```powershell
python lrc_to_ass.py --input-dir ".\songs" --output-dir ".\subtitles" --language auto --overwrite
```

To process a complete album tree, use `--album`. Every `.lrc` file below the
album is discovered recursively and its `.ass` file is written beside it:

```powershell
python lrc_to_ass.py --album ".\albums\repati-ki-chirunama" --language auto --theme cinematic --presentation-mode cinematic --overwrite
```

To keep source directories untouched, add `--output-dir`. The album-relative
track/output directory structure is reproduced below that destination:

```powershell
python lrc_to_ass.py --album ".\albums\repati-ki-chirunama" --output-dir ".\output\repati-ki-chirunama-subtitles" --theme cinematic --overwrite
```

### Telugu fonts and shaping

Install **Noto Sans Telugu** at the operating-system level, then restart the
terminal/application that runs FFmpeg. The converter checks common font folders
and warns if the requested family is not found. Pass a private font folder with
`--fonts-dir`; fonts are never downloaded automatically. Correct Telugu output
also requires an FFmpeg build whose `subtitles`/`ass` filter uses libass with
HarfBuzz shaping. Check with `ffmpeg -filters | findstr subtitles` on Windows or
`ffmpeg -filters | grep subtitles` on Linux/macOS.

The converter preserves Unicode and inserts automatic line breaks only at
whitespace, never inside Telugu grapheme clusters. libass performs the actual
font selection and shaping when the subtitle is burned in.

### Burn or preview subtitles with FFmpeg

From PowerShell, a normal full-video burn is:

```powershell
ffmpeg -i "input.mp4" -vf "ass='lyrics.ass'" -c:v libx264 -crf 18 -preset medium -c:a copy "output.mp4"
```

On Windows, prefer forward slashes inside filter paths and escape the drive
colon, for example `ass='D\:/Music/subtitles/lyrics.ass'`. Quote paths containing
spaces. A short preview can instead be created directly by the CLI:

```powershell
python lrc_to_ass.py --input "lyrics.lrc" --output "lyrics.ass" --overwrite --preview-input "input.mp4" --preview-output "preview.mp4" --preview-start 30 --preview-duration 15
```

Preview requires `ffmpeg` on `PATH`; conversion alone does not. If audio stream
copy is incompatible with the preview container, replace the documented
`-c:a copy` workflow with an appropriate audio encoder such as `-c:a aac`.

### Subtitle troubleshooting and limitations

- A missing-font warning means libass may substitute a font without Telugu
  glyphs. Install the requested family or supply `--fonts-dir`.
- Boxes, broken conjuncts, or misplaced vowel signs usually indicate a font or
  libass/HarfBuzz problem, not an encoding conversion.
- Standard LRC stores line start times, not exact sung end times. End times here
  are deliberately inferred from the next line and configured duration limits;
  this is not forced alignment.
- Long instrumental gaps remain subtitle-free because each line is capped by
  `--max-duration`. Very close or duplicate timestamps that cannot form a
  positive interval are skipped with a warning.
- Test the converter alone with
  `python -m pytest tests/test_lrc_to_ass.py`.

### Cinematic typography themes

Five deterministic, transparent ASS themes are included in `themes/`. They
alter typography and ASS override tags only; they never create a black layer or
replace source-video frames.

| Theme | Intended treatment | Default Telugu font |
| --- | --- | --- |
| `minimal` | Traditional accessible bottom subtitles | Noto Sans Telugu |
| `cinematic` | Large ivory lower-middle text with restrained zoom | Noto Serif Telugu |
| `poetic` | Spacious, asymmetric, gently rising serif text | Noto Serif Telugu |
| `hero` | Very large title/hook treatment with a dramatic reveal | Noto Serif Telugu |
| `kinetic` | Bold, controlled slide motion for energetic songs | Noto Sans Telugu |

`hero` uses Great Vibes for English when installed, but never applies that
Latin-only font to Telugu. Override language fonts independently with
`--telugu-font` and `--english-font`.

Examples for all five themes:

```powershell
python lrc_to_ass.py --input "lyrics.lrc" --output "minimal.ass" --theme minimal --overwrite
python lrc_to_ass.py --input "lyrics.lrc" --output "cinematic.ass" --theme cinematic --presentation-mode cinematic --overwrite
python lrc_to_ass.py --input "lyrics.lrc" --output "poetic.ass" --theme poetic --presentation-mode cinematic --overwrite
python lrc_to_ass.py --input "lyrics.lrc" --output "hero.ass" --theme hero --presentation-mode expressive --overwrite
python lrc_to_ass.py --input "lyrics.lrc" --output "kinetic.ass" --theme kinetic --presentation-mode cinematic --overwrite
```

Override a theme's movement or placement with `--animation` and `--layout`:

```powershell
python lrc_to_ass.py --input "lyrics.lrc" --output "lyrics.ass" --theme cinematic --animation soft_zoom --layout lower_middle --language te --overwrite
```

Animation presets are `fade`, `soft_zoom`, `gentle_rise`, `slide_left`,
`slide_right`, `dramatic_reveal`, and `none`. Layout presets are
`bottom_center`, `lower_middle`, `center`, `lower_left`, `lower_right`,
`title_center`, and `title_asymmetric`. Layout coordinates and font sizes scale
from the 1920×1080 design space to `--resolution`; safe margins remain inside
the video frame.

Add an independent title event without changing lyric timing:

```powershell
python lrc_to_ass.py --input "lyrics.lrc" --output "lyrics.ass" --theme cinematic --title "రేపటికి చిరునామా" --title-start 0 --title-duration 5 --overwrite
```

For an explicitly staggered two-element title, separate complete text elements
at a safe word boundary with `|`, for example
`--title "రేపటికి|చిరునామా"`. Each element receives its own positioned ASS
event; the converter never splits a Telugu word or grapheme automatically.

LRC does not identify verses or choruses. To style known sections, provide the
structure explicitly in `sections.json`:

```json
{
  "default_theme": "cinematic",
  "sections": [
    {"start": 10.0, "end": 40.0, "theme": "poetic"},
    {
      "start": 40.0,
      "end": 65.0,
      "theme": "hero",
      "animation": "dramatic_reveal",
      "layout": "title_center"
    }
  ]
}
```

```powershell
python lrc_to_ass.py --input "lyrics.lrc" --output "lyrics.ass" --presentation-mode expressive --sections-config "sections.json" --overwrite
```

Section ranges select existing events by their LRC start timestamp. They do not
retime, split, or infer lyrics. The SRT export contains only the original timed
lyrics, with no theme tags or independent title event.

#### Custom themes

Copy one of the JSON files in `themes/`, edit it, and pass it using
`--theme-config`. Supported properties cover separate Telugu and English fonts,
font size/weight, primary/accent/outline/shadow colors, outline and shadow
depth, blur glow, margins and safe area, wrapping, fades, animation, scale,
rotation, movement, and maximum animation time. Colors accept `#RRGGBB`,
`#AARRGGBB`, or native ASS `&HAABBGGRR&`; ASS alpha is `00` for opaque and `FF`
for transparent. Unknown properties and unsafe scale/rotation ranges are
rejected instead of silently ignored.

Command-line font, size, color, outline, shadow, margin, fade, animation, and
layout options override the selected JSON theme. Never add character spacing to
Telugu themes: complex vowel signs and conjuncts must remain a single shaping
run.

#### Preview and ASS/libass support

Previewing uses the existing image or video passed with `--preview-input`, so
the background is preserved:

```powershell
python lrc_to_ass.py --input "lyrics.lrc" --output "lyrics.ass" --theme cinematic --preview --preview-input "background.mp4" --preview-output "theme-preview.mp4" --preview-duration 15 --overwrite
```

The generated ASS uses standard libass override tags: `\an`, `\pos`, `\move`,
`\fad`, `\t`, `\fscx`, `\fscy`, `\frz`, and `\blur`. Movement never combines
conflicting `\pos` and `\move` tags, and fades/transforms are clamped to each
event's duration. Exit animation is limited to a fade because reliable reverse
movement/scaling would compete with readability near the next lyric. Effects
are timestamp-driven, not audio-beat detection.

This machine did not have `ffmpeg` available on `PATH` during development, so
its installed libass build could not be inspected. After installation, verify
the required filters locally:

```powershell
ffmpeg -version
ffmpeg -hide_banner -filters | Select-String -Pattern " ass | subtitles "
```

The optional render integration test is enabled with:

```powershell
$env:RUN_FFMPEG_TESTS = "1"
python -m pytest tests/test_cinematic_themes.py -m integration
```

ASS animation is time-based interpolation performed by libass. It does not
provide path easing comparable to motion-graphics software, semantic chorus
detection, per-glyph Telugu animation, or true glow compositing; `\blur` plus a
soft shadow is used as a restrained approximation.
