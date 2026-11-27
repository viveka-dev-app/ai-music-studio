"""Hand-directed, lyric-timed visual plan for One Day Offline."""
from __future__ import annotations

import json
import wave
from pathlib import Path

from ai_music_studio.media import existing_media


SONG = Path(__file__).resolve().parents[1] / "albums/small-revolutions/07-one-day-offline"
AUDIO = existing_media(SONG / "output/One Day Offline.wav")


def save(name: str, value: dict) -> None:
    (SONG / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


with wave.open(str(AUDIO), "rb") as wav:
    duration = wav.getnframes() / wav.getframerate()
assert duration == 194.0

man = ("The same first-person narrator, a man around 32 with medium-brown skin, a lean face, "
       "short slightly curly black hair, a small scar through his left eyebrow and light stubble; "
       "faded slate-blue overshirt over an off-white T-shirt, charcoal trousers, worn brown shoes, "
       "olive canvas tote on his right shoulder. Natural, restrained expression.")
baker = ("The same baker, a stocky man in his late 50s with warm brown skin, close-cropped salt-and-pepper "
         "hair, a neat moustache, flour-dusted cream apron over a rust-colored shirt.")
woman = ("The same corner-shop counter woman, about 55, medium-brown skin, silver-streaked dark hair "
         "in a low braid, olive cardigan and plain tan apron.")
child = ("The same child, about eight, short dark hair, bright mustard-yellow raincoat and navy rain boots; "
         "shown at a respectful observational distance.")
stranger = ("An unremarkable passerby in a dark green coat, glimpsed once without implying a relationship.")
places = {
    "street": "One compact, lived-in mixed-use neighborhood street: florist at one end, a narrow corner shop with an old tabletop radio, a small bakery next door, rain-dark pavement, a striped pedestrian crossing and low apartment windows. No legible signage.",
    "florist": "The florist on the same neighborhood street, with buckets of seasonal flowers under a plain canvas awning; wet pavement and the corner shop visible farther down the block.",
    "shop": "The same narrow corner shop on the neighborhood street: worn green-painted doorframe, small wooden counter, old cream tabletop radio, shelves of ordinary goods; bakery is next door. No readable packaging or signs.",
    "bakery": "The bakery next to the corner shop: fogged front glass, warm work lights, a steel toaster and flour-marked counter. No readable signage.",
    "crossing": "The striped crossing on the same block, with the corner shop and bakery receding behind it; wet asphalt and modest apartment windows.",
    "home": "The narrator's compact second-floor apartment: small wooden table by a window with narrow cream blinds, a single black charging cable, simple chair, muted walls and a view onto the same street."
}

concept = {
    "song": "One Day Offline",
    "language": "English",
    "source_audio": "output/One Day Offline.wav",
    "source_audio_status": "single available WAV; metadata.json has no selected_candidate or downloaded_master, so master approval is unconfirmed",
    "duration_seconds": duration,
    "theme": "Habit loosens its grip; the familiar neighborhood becomes audible again.",
    "central_narrative": "A man walks home after his phone dies beside a florist. Repeated reflexes to check it give way to the shop radio, the baker's laugh, a woman singing along and a child conducting at the curb. At home, he charges the phone but chooses the open blinds and the street beyond them.",
    "narrator": "The male first-person walker. The film stays near his changing attention, without implying he has had a life-changing revelation or condemning technology.",
    "central_emotion": "Wry disorientation becoming curiosity, then quiet ease.",
    "indirect_emotions": {"repeated_reach": "mild dependence and embarrassment", "burnt_toast": "permission for an imperfect ordinary day", "charger": "freedom to choose where attention goes"},
    "relationships": "The baker, counter woman, child and stranger are incidental neighbors, not family or romantic interests. Their small acts briefly share the narrator's walk.",
    "emotion_arc": ["noisy habitual attention", "small interruption", "amused listening", "shared street rhythm", "deliberate quiet at home"],
    "structure": {"intro": "broken beat and unsettled city details", "verse_1": "phone loss and repeated checking", "refrain_1": "baker's laugh opens the frame", "verse_2": "other people become vivid", "refrain_2": "the same block is heard differently", "bridge": "charger provides a small choice", "final_refrain": "the melody persists after the shop shuts", "outro": "the street remains visible through open blinds"},
    "visual_style": "Observational indie cinema with trip-hop rhythm: tactile 35 mm style grain, natural skin and weathered surfaces, occasional shallow focus, off-center compositions and patient environmental frames. A radio-led sound perspective is suggested visually through listening and shared rhythm, never literal sound waves.",
    "art_direction": "Ordinary contemporary street and apartment, imperfect flowers, fogged bakery glass, wet road and practical clutter. Clothes remain unchanged across the one-day story.",
    "palette_and_lighting": "Noon begins with cool concrete blue and green under overcast light. Bakery tungsten and the yellow raincoat introduce small warm notes. Evening grows deep teal and amber; the apartment remains subdued, with street light entering after the blinds open. No generic sunset.",
    "motifs": ["hand reaching toward an unavailable phone", "old radio as a shared pulse", "glass and windows changing from reflective barriers to openings", "yellow raincoat as a fleeting rhythmic accent", "the same street heard and seen twice"],
    "characters": {"narrator": man, "baker": baker, "counter_woman": woman, "child": child, "stranger": stranger},
    "environments": places,
    "beginning": "A habitual, distracted walk and a dead screen.",
    "development": "The radio and accidental bakery humor draw his gaze outward; an ordinary ensemble briefly forms around the song.",
    "climax": "The charged phone sits untouched while his attention stays with the song and street.",
    "resolution": "He opens the blinds onto the same neighborhood at night.",
    "continuity_method": "Repeat identity and place descriptions in every relevant generation prompt. Establish a visually reviewed narrator reference with scene 03 and reuse it where the image service accepts local references. Independent generations cannot guarantee exact facial identity.",
    "image_rules": "Exactly 24 final 16:9 PNG stills for 1920x1080 delivery; natural anatomy, no readable text, numbers, captions, logos, subtitles or watermark. Keep phone screens blank or illegible."
}

# Start, end, section, lyric, purpose, emotion, cast, place, camera, light, action, movement.
shots = [
    (0, 9, "Intro", "broken beat", "Establish the walk as a practiced route", "contained restlessness", [], "street", "high wide through rain-specked upstairs glass", "cool overcast noon", "A modest mixed-use street continues its routines beneath damp awnings; the florist, corner shop and bakery are all geographically legible, with a lone blue-clad walker small in the frame.", "slow downward tilt"),
    (9, 18, "Intro", "instrumental lead-in", "Introduce the private rhythm of checking", "automatic preoccupation", ["narrator"], "florist", "intimate waist-level tracking detail", "cool daylight, faint flower color", "The narrator walks past flower buckets, one hand already near the phone in his pocket while the other holds his tote strap; flowers and people pass in soft peripheral blur.", "gentle side tracking"),
    (18, 25, "Verse 1", "My phone died by the florist / With a map still on the screen", "Make the interruption concrete", "momentary inconvenience", ["narrator"], "florist", "over-shoulder close-up with face edge visible", "flat daylight and muted petals", "He holds a phone whose map is only an unrecognizable blur before the screen goes black; flower buckets and the shop down the block anchor the location. No readable interface.", "small push toward black screen"),
    (25, 33.66, "Verse 1", "I knew the way back home / But checked the road out of habit", "Show familiarity and reflex together", "self-aware uncertainty", ["narrator"], "street", "long frontal street view", "cool gray with distant tungsten", "At a familiar fork in the same block, his feet already follow the right route while his gaze drops to the inert phone; homeward street geometry leads beyond him.", "slow lateral drift"),
    (33.66, 39.90, "Verse 1", "I reached for it at noon / I reached for it again", "Repeat the gesture without repeating a composition", "mild embarrassment", ["narrator"], "street", "tight profile reflection in dark shop glass", "overcast blue reflected against interior amber", "His hand reaches toward an empty-feeling pocket; a second reflection of the same gesture appears in the shop window while actual street life stays beyond the glass.", "locked hold"),
    (39.90, 48.72, "Verse 1", "Then I heard a little radio / Playing from the corner shop", "Transfer attention from screen to sound", "first curiosity", ["narrator", "counter_woman"], "shop", "low close-up on radio with deep background", "warm interior against cool doorway", "An old cream tabletop radio sits on the counter; in the open doorway the narrator turns his head toward it, while the counter woman works quietly behind. No readable dial marks.", "rack focus radio to listener"),
    (48.72, 53.76, "Refrain 1", "The day went on", "Widen into the uninterrupted neighborhood", "light release", ["narrator"], "street", "wide at pedestrian height", "soft cool daylight with small amber pockets", "The street moves around the paused narrator: ordinary customers pass between the florist, shop and bakery; he lets them pass and listens.", "measured dolly backward"),
    (53.76, 61.28, "Refrain 1", "The baker burnt the toast / And laughed before I could", "Give the first human comic beat", "surprised amusement", ["baker", "narrator"], "bakery", "medium interior seen through fogged glass", "practical bakery gold", "A single overdone slice of toast lies by the toaster; the flour-dusted baker laughs at his own mistake, with the narrator at the doorway sharing the moment in a restrained half-smile. No smoke spectacle.", "gentle push through glass"),
    (61.28, 73.99, "Refrain 1", "Without a little light / I'd walked this road for years", "Reframe a known route as newly textured", "recognition", ["narrator"], "street", "rear wide with strong foreground texture", "late-afternoon gray, warm shop glows", "The narrator continues along the same block without looking at the phone; puddle reflections, a bicycle wheel and the radio shop doorway now hold equal visual weight.", "unhurried follow"),
    (73.99, 80.14, "Verse 2", "The woman at the counter / Knew the old song word for word", "Reveal another person carrying the melody", "shared ease", ["counter_woman"], "shop", "close three-quarter portrait behind counter", "soft amber on face, green doorframe", "The counter woman mouths along to the radio while arranging ordinary goods; her pleasure is private and matter-of-fact, with the old radio visible behind her.", "subtle handheld sway"),
    (80.14, 88.93, "Verse 2", "A kid in a yellow raincoat / Kept conducting at the curb", "Give the music an unplanned street conductor", "playful wonder", ["child", "narrator"], "crossing", "low wide from across the curb", "yellow against damp teal street", "The child in a yellow raincoat casually marks the radio rhythm with one hand while waiting safely on the curb; the narrator notices from several steps back. No theatrical performance.", "small pan with conducting hand"),
    (88.93, 101.51, "Verse 2", "I waited for the crossing / Without counting down the time / A stranger asked the hour / I had to look at the sky", "Let patience replace the countdown", "open, slightly comic awareness", ["narrator", "stranger"], "crossing", "side-on medium two-shot with ample street", "cool evening approach", "At the crossing, a passerby asks the narrator something; he glances up toward the changing sky rather than at a device. The crossing signal remains out of frame; no readable clock or sign.", "slow tilt from hands to sky"),
    (101.51, 108, "Refrain 2", "The day went on / The baker burnt the toast", "Revisit the shared joke as a memory trace", "warm recognition", ["baker"], "bakery", "still-life close-up from counter level", "bakery amber deepening", "A charred toast corner, crumbs and the baker's flour-marked hand clearing the counter; a hint of his smile sits soft beyond focus. A changed viewpoint makes this a remembered detail, not a replay.", "slow micro push"),
    (108, 114, "Refrain 2", "And laughed before I could", "Let the narrator answer that laugh", "unforced joy", ["narrator"], "street", "medium side profile with bakery behind", "amber spill into blue dusk", "Outside the bakery, the narrator smiles to himself while walking, not posing for camera; the bakery window recedes behind him.", "tracking parallel"),
    (114, 120, "Refrain 2", "Without a little light / I'd walked this road for years", "Make the familiar place quietly strange", "attentive calm", [], "street", "architectural wide from inside shop doorway", "blue dusk and interior green-amber", "The same florist, crossing, shop and bakery line up across a wet street, now heard and observed through small gestures of passersby; the narrator is a tiny figure heading home.", "locked frame with passing foreground"),
    (120, 129.14, "Refrain 2", "And never heard it like tonight", "Hold a listening portrait before home", "full attention", ["narrator"], "street", "intimate rear three-quarter close-up", "dusk teal and practical street lamps", "At the edge of the block, the narrator pauses with the phone resting inert in his loose hand; he faces back toward the shop radio's direction, relaxed shoulders and no grand epiphany.", "slow orbit a few degrees"),
    (129.14, 136.07, "Bridge", "When I got home the charger / Was exactly where I'd left it", "Present the ordinary choice", "quiet pause", ["narrator"], "home", "high-angle tabletop view", "single subdued apartment lamp", "A black charging cable waits exactly where it usually sits on the small wooden table; the narrator has just entered and sets his tote on the chair. No dramatic symbolism or written labels.", "slow downward settle"),
    (136.07, 144.23, "Bridge", "I plugged the cable in / Then let the phone sit on the table", "Show action without compulsive follow-through", "deliberate ease", ["narrator"], "home", "close side view across table toward window", "soft interior tungsten, deep blue outside", "His hand plugs in the phone, then leaves it face down on the table; the blinds and a thin seam of street light hold the background. Natural hands and cable anatomy.", "pull focus hand to blinds"),
    (144.23, 151.52, "Final Refrain", "The day went on / The shop had closed its shutters", "Show the neighborhood after its music stops", "gentle absence", [], "street", "street-level wide at night", "cool blue-black, isolated amber windows", "The same corner shop has its plain metal shutter down; the bakery and florist are dark, and damp pavement retains the day's reflections. No legible signage or graffiti.", "slow forward glide"),
    (151.52, 159.34, "Final Refrain", "But the song was in my head / The day went on / And so did I", "Carry the melody home internally", "quiet continuity", ["narrator"], "home", "medium portrait in window reflection", "subdued lamp and reflected street points", "Inside the apartment, the narrator almost unconsciously taps two fingers on the window frame to the remembered tune; the phone stays on the table behind him.", "barely perceptible side slide"),
    (159.34, 163.73, "Final Refrain", "I left the screen beside me", "Make the phone peripheral", "settled choice", ["narrator"], "home", "low table detail with narrator beyond", "warm dim table, cool window seam", "The charging phone lies face down and out of focus in the near foreground; beyond it the narrator stands at the cream blinds, hand nearing the cord.", "rack focus table to figure"),
    (163.73, 174, "Final Refrain to outro", "And opened up the blinds", "Resolve the window motif through a physical action", "release", ["narrator"], "home", "rear medium-wide facing window", "street lights entering a dim room", "From behind, the narrator opens the narrow cream blinds; the same block appears below, ordinary apartment windows and wet street, as light spreads across the wall. Phone stays unseen on the table.", "slow push toward opening"),
    (174, 183, "Outro", "radio fragment", "Let the exterior echo the small melody", "afterglow", [], "street", "high wide from apartment window", "night teal with warm household rectangles", "From the now-open apartment window, the same shop shutter, florist awning, bakery and crossing sit in one quiet geography; a late pedestrian crosses naturally. No spectacle.", "nearly still hold"),
    (183, 194, "Outro", "radio fragment fades", "Finish on ongoing life and open attention", "peaceful continuation", ["narrator"], "home", "wide from the room's back corner", "low tungsten and soft street spill", "The narrator sits beside the open blinds, looking out at the same street rather than toward camera; the plugged-in phone rests small and face down on the wooden table. Room and city share the last frame.", "very slow pull back"),
]

assert len(shots) == 24
assert shots[0][0] == 0 and shots[-1][1] == duration
assert all(a[1] == b[0] for a, b in zip(shots, shots[1:]))

identities = {"narrator": man, "baker": baker, "counter_woman": woman, "child": child, "stranger": stranger}
scenes = []
for number, (start, end, section, lyric, purpose, emotion, cast, place, framing, lighting, action, movement) in enumerate(shots, 1):
    prompt = (f"Use case: photorealistic-natural. Asset: one 16:9 film still for a 1920x1080 music video. "
              f"Scene: {action} Environment continuity: {places[place]} "
              + ("Character continuity: " + " ".join(identities[c] for c in cast) + " " if cast else "")
              + f"Camera: {framing}. Light and grade: {lighting}. "
              "Observational indie-film photography, tactile 35 mm style grain, credible human anatomy, lived-in surfaces, restrained expressions and compositional depth. "
              "One coherent single frame; no collage, readable text or numbers, captions, subtitles, logos, watermarks, generic sunset or theatrical melodrama.")
    scenes.append({"number": number, "section": section, "lyric_anchor": lyric,
                   "narrative_purpose": purpose, "emotion": emotion, "characters": cast,
                   "environment": place, "framing": framing, "lighting_palette": lighting,
                   "image_prompt": prompt, "camera_movement": movement,
                   "start_seconds": start, "end_seconds": end,
                   "duration_seconds": round(end - start, 2),
                   "timing_note": "LRC vocal anchor; cut position refined by director" if start in {18, 73.99, 88.93, 101.51, 129.14, 144.23, 159.34, 163.73} else "director estimate between LRC anchors"})

save("visual-concept.json", concept)
save("storyboard.json", {"audio": str(AUDIO.relative_to(SONG)).replace("\\", "/"),
                         "duration_seconds": duration,
                         "timing_source": "194-second WAV duration and existing LRC vocal anchors; intermediate and outro cuts are director estimates, not measured beat/transient detections",
                         "scenes": scenes})
save("generation-manifest.json", {
    "song": "One Day Offline", "provider": "OpenAI built-in image generation tool (planned)",
    "model": "not exposed by built-in tool", "parameters": {"prompt_source": "storyboard.json image_prompt",
    "requested_aspect_ratio": "16:9", "delivery_size": [1920, 1080],
    "delivery_transform": "aspect-preserving crop or padding and resize if native size differs; never stretch",
    "transparent_background": False},
    "generation_status": "planned; no image-generation calls made; selected audio master and generation authorization unconfirmed",
    "image_count": 0, "requested_image_count": 24,
    "costs": {"actual_usd": None, "estimated_usd": None,
              "note": "Built-in image tool does not expose per-image pricing or billing"},
    "scenes": {str(i): {"file": f"images/scene-{i:02}.png", "status": "planned", "attempts": 0}
               for i in range(1, 25)}})
save("quality-report.json", {
    "status": "awaiting image generation", "checked_images": 0, "passed": 0,
    "missing_count": 24, "contact_sheet_status": "not created; no generated images to summarize",
    "scenes": [{"scene": i, "file": f"images/scene-{i:02}.png", "passed": False,
                "issues": ["not generated"]} for i in range(1, 25)],
    "manual_review_required": ["lyric and emotional fit", "character and environment continuity",
                               "anatomy and rendering artifacts", "unwanted text or watermark",
                               "composition and repetition"]})
print(f"Planned {len(scenes)} scenes across {duration:.2f} seconds")
