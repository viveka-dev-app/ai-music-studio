"""Hand-direct the 24-scene plan for Leave the Group Chat from its WAV and LRC."""
from __future__ import annotations

import json
import math
import re
import wave
from array import array
from pathlib import Path

from ai_music_studio.media import existing_media

SONG = Path(__file__).resolve().parents[1] / "albums/small-revolutions/04-leave-the-group-chat"
AUDIO = existing_media(SONG / "output/Leave the Group Chat.wav")
LRC = SONG / "output/Leave the Group Chat.lrc"


def write(name: str, value: dict) -> None:
    (SONG / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


with wave.open(str(AUDIO), "rb") as stream:
    duration = stream.getnframes() / stream.getframerate()
    assert stream.getsampwidth() == 2
    sample_rate = stream.getframerate()
    channels = stream.getnchannels()
    # One-second RMS is used only for broad energy context, never as beat detection.
    rms = []
    while block := stream.readframes(sample_rate):
        samples = array("h")
        samples.frombytes(block)
        rms.append(math.sqrt(sum(value * value for value in samples) / len(samples)) / 32768)

anchors = {}
for minute, second, line in re.findall(r"\[(\d+):(\d+\.\d+)\](.+)", LRC.read_text(encoding="utf-8-sig")):
    anchors[line] = int(minute) * 60 + float(second)

identity = {
    "Mara": "Mara, the first-person female narrator, around 30, medium brown skin, slim build, softly angular face, dark almond eyes, straight brows, shoulder-length dark wavy hair tucked behind her left ear; loose charcoal T-shirt, faded blue jeans, small brass hoop earrings. Restrained, observant expression; no visible tears.",
    "Nina": "Nina, a longtime friend only in warm memory and the saved photograph, around 30, warm olive skin, round face, short dark curly hair, small gap between front teeth; rust-colored linen shirt and dark trousers. Their friendship is affectionate and ordinary; no claim that Nina sent the cruel joke.",
}
places = {
    "apartment": "Mara's modest upper-floor apartment: narrow kitchen opening into a small living room, pale plaster walls, dark green sofa, low oak table, unglazed cobalt-blue ceramic mug, brushed-steel kettle on a two-burner stove, balcony door at frame right. Keep this geography consistent. No visible writing or branding.",
    "balcony": "The same apartment's small balcony beyond the frame-right door: weathered concrete floor, waist-high black metal rail, two potted herbs, anonymous neighboring windows and a quiet urban courtyard. Never a scenic overlook.",
    "summer_memory": "A remembered, ordinary summer gathering: a borrowed picnic table under leafy shade in a neighborhood courtyard, mismatched plain cups, late afternoon light, a few friends in casual clothes. No party spectacle or identifiable city.",
    "birthday_memory": "A remembered birthday in Mara's same apartment before the current evening: modest homemade cake on the low oak table, small unmarked candles, friends sitting close on the dark green sofa; the same kitchen and balcony door remain in place.",
}
style = ("Intimate poetic realism for minimal electronic dream pop, tactile contemporary photography, restrained 35mm grain, believable human anatomy and hands, lived-in surfaces, horizontal cinematic 16:9 composition intended for 1920x1080. "
         "Phone interfaces and photographs must contain no readable words, numbers, logos or synthetic lettering. No captions, subtitles, watermarks, collage or split screen. Avoid melodrama, glamour lighting and generic sunset imagery.")

concept = {
    "title": "Leave the Group Chat",
    "language": "English",
    "source_audio": "output/Leave the Group Chat.wav",
    "genre_and_atmosphere": "Sparse electronic dream pop with a hushed female voice; 94 BPM is a production target, not a measured beat. Soft rhythmic phone-like sounds give way to a near-silent bridge and ambient room-tone outro.",
    "song_interpretation": {
        "story": "At 1:06 a woman sees a group photo from which someone has been excluded. Her objection is ignored under a sticker and routine chatter. She waits for acknowledgement, remembers sincere good times in the same circle, saves one meaningful photograph, then chooses quiet domestic time over a final argument.",
        "narrator": "Mara is the first-person woman. The imagery stays close to her perception; the person cropped from the shared picture is never identified.",
        "central_emotion": "Hurt at casual exclusion, complicated by genuine affection, gradually becoming a calm boundary.",
        "relationships": "Mara and Nina shared real friendship. Other group members remain indistinct. The song does not establish who made or sent the cropped image, or whether Nina was involved.",
        "indirect_emotions": "The empty edge of a photograph, an unused place at a remembered table, the phone's small pool of light, and the space reclaimed around a cup express social absence and relief without tears.",
        "cultural_context": "Contemporary urban social life is specified; no country or ethnic custom is. The apartment, clothing and gathering remain ordinary and unspecific.",
        "emotional_arc": "Startled unease in verse one; suspended expectation in the first refrain; warm, painful recognition in verse two; a more conscious wait in the second refrain; decisive quiet in the near-silent bridge; gentle permission and open air in the final refrain and outro.",
    },
    "central_narrative": "One evening in Mara's apartment is interrupted by a group chat. Brief memories reveal why leaving costs something. The camera and light gradually withdraw attention from the phone and give the room and balcony back to her.",
    "characters": {name: {"role": "narrator" if name == "Mara" else "friend in memory", "reference_description": desc} for name, desc in identity.items()},
    "environments": places,
    "visual_style": "Observational indie-film photography with quiet metaphor in framing, negative space and recurring objects. Present-tense apartment images alternate with softer, handheld-feeling memories.",
    "art_direction": "No visible app UI text. A legible group chat is unnecessary: phone glow, tiny abstract typing dots and reactions establish the digital event. Memories are physically ordinary, not dreamy fantasy.",
    "palette_and_lighting": "Present: cool blue-violet phone spill against practical tungsten kitchen light. Memories: muted green and honey daylight, slightly softer grain. Final: natural blue-hour courtyard light and warm apartment glow, with no golden-hour spectacle.",
    "motifs": ["three unfocused points of phone light", "cropped edge and empty space", "blue ceramic mug", "the balcony threshold", "phone glow shrinking as the room expands"],
    "narrative_structure": {"beginning": "The group photo arrives and the objection vanishes in chatter", "development": "Waiting and real memories make separation difficult", "climax": "Mara saves a good memory and declines a goodbye performance as the kettle clicks", "resolution": "She carries tea outside and lets the ordinary evening continue"},
    "continuity_method": "Use the same identity and location descriptions in each relevant prompt. Establish a visually reviewed Mara reference in the first generation and reuse it if the chosen provider supports image references. Without reference conditioning, identity can be guided but not guaranteed.",
}

# Cuts at vocal starts follow the LRC; cuts during instrumental passages are estimates.
rows = [
    (0, 10, "Intro", "phone vibration / soft synth", "Establish her own room before interruption", "unoccupied calm", ["Mara"], "apartment", "wide from living-room corner", "cool evening window, one warm kitchen practical", "Mara crosses the small apartment toward the kitchen, unaware of the phone resting on the low table. Let her be small within a familiar, comfortable room.", "slow lateral track"),
    (10, 20.72, "Intro", "phone vibration", "Let a small signal disturb the ordinary", "subtle apprehension", [], "apartment", "low still life close-up", "blue phone spill on oak, dim room beyond", "A face-down phone vibrates on the low oak table beside the empty cobalt-blue mug; the dark green sofa and balcony door stay soft in the background. No visible screen content.", "tiny inward push"),
    (20.72, 25.89, "Verse 1", "a picture came / someone cropped right out", "Reveal the exclusion without inventing its target", "quiet shock", ["Mara"], "apartment", "over-shoulder close-up", "cold screen glow across hands", "Mara holds a phone showing an indistinct group photograph whose abrupt edge cuts away a person's shoulder; the excluded person's identity is impossible to read. Her natural fingers frame the phone, no readable interface or lettering.", "subtle rack focus to cropped edge"),
    (25.89, 31.17, "Verse 1", "twenty laughing faces / nobody asking why", "Show collective indifference", "alienation", ["Mara"], "apartment", "medium profile with phone in foreground", "blue-violet foreground, muted tungsten back wall", "Mara studies the phone while its tiny bright reflection repeats in the dark window behind her; the room is present but she has momentarily disappeared into the screen. No crowd materializes in the apartment.", "slow sidestep"),
    (31.17, 36.38, "Verse 1", "I typed, that's not so funny / watched the little dots", "Give her objection a physical act", "cautious courage", ["Mara"], "apartment", "extreme close-up on hands and edge of face", "isolated phone light, deep charcoal shadows", "Mara's thumb hovers after sending a message; do not depict legible words. Her jaw and one eye appear beyond the phone, focused and still. Three soft, unreadable points of light are reflected on the tabletop.", "micro push toward eye"),
    (36.38, 41.91, "Verse 1", "somebody sent a sticker / conversation moved along", "Show the objection being buried", "dismissal", [], "apartment", "top-down detail", "cool rectangular glow on worn oak", "The phone lies among everyday objects on the table; its screen is an abstract wash of colorful reaction shapes and unreadable lines, visually swallowing one small plain message. The empty mug waits beside it; no legible text or icons.", "slow pull out"),
    (41.91, 52.39, "Refrain 1", "three little dots / words that never came", "Stretch the unanswered wait", "suspended hope", ["Mara"], "apartment", "wide with doorway as frame", "phone light within a mostly dark room", "Mara sits at the far end of the green sofa holding the phone loosely; the warm kitchen is visible through the doorway but she has not moved. Leave generous dark negative space on the opposite half of frame.", "locked hold with slight push"),
    (52.39, 60.5, "Refrain 1", "I don't have to wait / make myself some tea", "Introduce a possible boundary", "tentative self-kindness", ["Mara"], "apartment", "medium from kitchen threshold", "warm stove practical entering cool blue room", "Mara looks from the phone toward the brushed-steel kettle, a small choice forming rather than a sudden triumph. The blue mug is still empty on the low table.", "gentle pan toward kettle"),
    (60.5, 73, "Instrumental passage", "synth and room sound", "Let the decision remain unfinished", "hesitation", [], "apartment", "close-up through glass reflection", "soft steel and muted amber", "The still empty cobalt mug is reflected faintly in the dark balcony glass while the phone glows out of focus behind it. Three tiny bokeh points hang in the reflection, then dissolve into ordinary room light.", "slow focus drift"),
    (73, 85.82, "Instrumental passage", "lead-in to verse two", "Make room for memory", "nostalgia approaching", ["Mara"], "apartment", "high angle over table", "phone blue mixed with warmer lamp", "Mara scrolls back through old, blurred photographs on the phone; one candid image briefly brings a genuine half-smile. The room's same table, sofa and balcony door remain legible. No readable dates or message text.", "slow downward tilt"),
    (85.82, 91.26, "Verse 2", "photos from the summer / a joke I used to like", "Prove the past had warmth", "real affection", ["Mara", "Nina"], "summer_memory", "loose wide at picnic-table height", "leaf-filtered summer afternoon", "At the ordinary courtyard picnic table, Mara and Nina laugh together over a small private joke while two other friends sit softly out of focus. The laughter is spontaneous and believable; no exaggerated party staging.", "gentle handheld-feeling drift"),
    (91.26, 96.57, "Verse 2", "birthdays / nights we talked till five", "Show depth and duration of friendship", "warmth edged with loss", ["Mara", "Nina"], "birthday_memory", "intimate two-shot across table", "small candle glow and blue pre-dawn window", "In a remembered late birthday evening, Mara and Nina sit close at the oak table after the others have gone, talking beside a modest cake with extinguished candles. The dark green sofa and balcony door confirm this is the same apartment.", "small arc around table"),
    (96.57, 101.32, "Verse 2", "it wasn't all pretending / hard to leave", "Allow contradictory truths to coexist", "grief without spectacle", ["Mara"], "apartment", "close-up three-quarter face", "cool present with soft warm photo reflection", "Back in the present, Mara's face is lit by a faint warm memory on the phone, then by the cooler room; she neither smiles fully nor cries. Give the unsaid conflict time in her eyes.", "slow restrained push"),
    (101.32, 107.28, "Verse 2", "saved the photo of us laughing / shut off the screen", "Keep a good memory while ending the exchange", "gentle resolve", ["Mara", "Nina"], "apartment", "overhead on phone and palm", "last blue phone glow against warm table", "An indistinct candid photograph of Mara and Nina laughing fills the phone briefly; Mara's hand presses the side button and the screen goes dark. The photograph carries no text and their faces remain naturally formed.", "tilt to darkening screen"),
    (107.28, 117.76, "Refrain 2", "three little dots / words that never came", "Revisit the refrain with changed awareness", "sad acceptance", ["Mara"], "apartment", "reverse wide from kitchen", "phone now dark, warm kettle practical", "Mara stands at the kitchen counter while the dark phone remains on the distant low table. She has not yet moved it or destroyed it; its visual power is reduced by the wider view of her room.", "slow pull back"),
    (117.76, 128.62, "Refrain 2", "put this down / make myself some tea", "Turn permission into an action", "steadier care", ["Mara"], "apartment", "low medium at stove", "warm under-cabinet light, cool balcony edge", "Mara pours water into the brushed-steel kettle with one hand, the same cobalt mug waiting on the counter. Natural hand anatomy; the phone is no longer in frame. The action is ordinary and precise.", "gentle side track"),
    (128.62, 139, "Bridge", "no goodbye paragraph", "Reject the performance of a final statement", "release", [], "apartment", "tight still life of sofa and phone", "near-silent dim blue with one warm edge", "The phone rests face down at the edge of the low table beside an empty sofa cushion; there is no farewell note, typed paragraph or visible app screen. Let the negative space feel peaceful rather than punitive.", "locked frame"),
    (139, 149.28, "Bridge", "no final clever line / kettle clicked", "Mark the quiet climax with a domestic sound", "relief arriving", ["Mara"], "apartment", "close-up from counter level", "single amber kitchen practical", "The brushed-steel kettle has just clicked off; Mara's hand reaches toward its handle, with her charcoal shirt and familiar hoop earring softly visible behind. Tiny steam against the dark kitchen, no dramatic flare.", "rack focus from switch to hand"),
    (149.28, 156.43, "Bridge to final refrain", "the room was finally mine / three little dots", "Return ownership of the room", "spacious calm", ["Mara"], "apartment", "very wide from balcony doorway", "balanced amber room and cool courtyard", "Mara stands alone in her familiar apartment holding the filled cobalt mug. The phone is a small dark object on the far table; her space is full of ordinary life, not abandonment.", "slow pull through doorway"),
    (156.43, 162.21, "Final refrain", "they can carry on without me / that's okay", "Accept that the group continues elsewhere", "non-defensive freedom", ["Mara"], "apartment", "medium rear three-quarter", "soft interior warmth, blue doorway", "Mara turns away from the sofa and walks toward the balcony with the mug, leaving the phone behind. Her posture is loose and unforced; no victorious look back.", "follow toward door"),
    (162.21, 167.2, "Final refrain", "three little dots / fading from my day", "Let the digital motif lose force", "detachment", [], "apartment", "macro on dark tabletop", "natural room light replacing screen glow", "Three small bokeh points from outside are faintly reflected in the dark phone glass, then become just ordinary lights in the room. The same low oak table and green sofa establish place; no visible interface.", "slow focus pull to room"),
    (167.2, 175, "Final refrain", "I took my cup outside / let the evening stay", "Cross the threshold physically", "quiet agency", ["Mara"], "balcony", "medium from inside through open door", "blue-hour courtyard and warm interior spill", "Mara steps onto the narrow balcony carrying the cobalt mug, her hand briefly touching the black rail. The two potted herbs and neighboring windows are ordinary and close; no scenic vista.", "slow track through doorway"),
    (175, 190, "Outro", "ambient room tone", "Allow unhurried time to return", "settled openness", ["Mara"], "balcony", "wide profile with negative space", "gentle blue hour, warm rectangle behind", "Mara sits on a simple balcony chair with the mug in both hands; neighboring windows glow softly across the small courtyard. She watches the evening, neither posing nor staring dramatically into distance.", "very slow lateral drift"),
    (190, duration, "Outro", "ambient room tone", "End on presence rather than a phone decision", "peace without erasure", [], "balcony", "still life wide from courtyard side", "deepening ordinary dusk, soft apartment practical", "The cobalt mug rests on the balcony rail beside two potted herbs; through the open door, Mara moves naturally inside her warmly lit room, and the dark phone is barely discernible on the far table. Hold the modest continuity of life.", "locked hold and gentle pull out"),
]

assert len(rows) == 24
assert rows[0][0] == 0 and rows[-1][1] == duration
assert all(abs(a[1] - b[0]) < 0.001 for a, b in zip(rows, rows[1:]))
assert channels == 2 and sample_rate == 48000

scenes = []
vocal_starts = {round(v, 2) for v in anchors.values()}
for number, (start, end, section, lyric, purpose, emotion, people, place, framing, lighting, action, movement) in enumerate(rows, 1):
    refs = " ".join(identity[name] for name in people)
    prompt = (f"{action} Location continuity: {places[place]} "
              f"Character continuity: {refs} Camera and composition: {framing}. "
              f"Lighting and grade: {lighting}. {style}")
    scenes.append({
        "number": number, "section": section, "lyric_anchor": lyric,
        "narrative_purpose": purpose, "emotion": emotion, "characters": people,
        "environment": place, "framing": framing, "lighting_palette": lighting,
        "image_prompt": prompt, "camera_movement": movement,
        "start_seconds": round(start, 3), "end_seconds": round(end, 3),
        "duration_seconds": round(end - start, 3),
        "timing_note": "LRC vocal entry" if round(start, 2) in vocal_starts else "director estimate between LRC anchors",
    })

sections = [
    ("intro", 0, 20.72), ("verse_1", 20.72, 41.91),
    ("refrain_1_and_instrumental", 41.91, 85.82),
    ("verse_2", 85.82, 107.28), ("refrain_2", 107.28, 128.62),
    ("near_silent_bridge", 128.62, 151.74),
    ("final_refrain", 151.74, 169.18), ("outro", 169.18, duration),
]
energy = []
for label, start, end in sections:
    values = rms[int(start):max(int(start) + 1, math.ceil(end))]
    energy.append({"section": label, "start_seconds": start, "end_seconds": end,
                   "mean_normalized_rms": round(sum(values) / len(values), 4)})

board = {
    "audio": str(AUDIO.relative_to(SONG)).replace("\\", "/"),
    "duration_seconds": round(duration, 3),
    "timing_source": "Measured WAV duration and LRC vocal starts; cuts within lines and instrumental passages are director estimates",
    "audio_analysis": {"method": "One-second normalized RMS over 16-bit stereo PCM for broad energy only; section boundaries from LRC and lyrical structure, not beat detection", "sections": energy},
    "scenes": scenes,
}
manifest = {
    "provider": None, "model": None,
    "parameters": {"target_aspect_ratio": "16:9", "video_output": [1920, 1080], "format": "PNG", "reference_conditioning": "provider-dependent"},
    "costs": {"actual_usd": None, "estimated_usd": None, "note": "No image-generation calls made"},
    "status": "planned; selected master and image generation await explicit authorization",
    "image_count": 0, "generation_requests": 0,
    "scenes": {str(i): {"status": "planned", "file": f"images/scene-{i:02}.png"} for i in range(1, 25)},
}

write("visual-concept.json", concept)
write("storyboard.json", board)
write("generation-manifest.json", manifest)
print(f"Planned {len(scenes)} continuous scenes over {duration:.3f} seconds")
