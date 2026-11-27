"""Hand-directed, LRC-aligned visual plan for The Empty Shopfront."""
from __future__ import annotations

import json
import wave
from pathlib import Path

from ai_music_studio.media import existing_media

SONG = Path(__file__).resolve().parents[1] / "albums/small-revolutions/08-the-empty-shopfront"
AUDIO = existing_media(SONG / "output/The Empty Shopfront.wav")
with wave.open(str(AUDIO), "rb") as wav:
    duration = wav.getnframes() / wav.getframerate()

woman = "Leah, a 34-year-old woman with olive skin, softly angular face, dark brown eyes, shoulder-length dark curly hair tied low, wearing a faded rust cardigan over a cream shirt, dark jeans, and a small brass key on a cord"
man = "Sam, her 31-year-old brother, with olive skin, broad nose, short dark wavy hair, light stubble, wearing a worn indigo work shirt with rolled sleeves and charcoal trousers"
guest = "an older woman in her sixties with warm brown skin, silver hair in a loose bun, and a plum wool coat, carrying a well-used wooden sewing box"
boy = "a shy boy about thirteen with medium brown skin, close dark curls, a moss-green raincoat, and a battered acoustic guitar case"
shop = "The same modest former family shop on an ordinary small-town high street: faded cream facade, blue painted wooden door, one blank faded signboard with a missing final-letter-shaped patch but no readable lettering, tiny brass bell above the door, front window, scuffed honey-brown floor, long worn counter, shallow back sink, narrow drawer of buttons."
concept = {
    "title": "The Empty Shopfront", "language": "English", "genre": "indie folk-electronica / alt-pop duet",
    "song_interpretation": {
        "theme": "Two siblings reopen a dormant family shop as a place where neighbors can make things together.",
        "narrators": "The sister sings verses one and three; her brother answers in verses two and four; they share the choruses and bridge.",
        "central_emotion": "Tentative hope becoming quiet communal belonging.",
        "relationships": "Leah and Sam are siblings and co-caretakers of the former family shop. The older woman and boy are visitors, not relatives.",
        "implied_history": "The family shop has been shut since an unspecified winter; its retained calendar and buttons suggest a lived history without depicting death or inventing a cause for closure.",
        "indirect_emotions": "Hesitation lives in the key and the unrepaired sign; generosity lives in a working light and an always movable extra chair.",
        "emotional_arc": "Closed and hesitant; tentative practical work; hope without guarantees; first visitors; acceptance of empty days; realization that an open door matters more than renovation; a room filled with voices; unhurried afterglow.",
        "structure": "Rolling-shutter and guitar intro, alternating sibling verses, shared choruses, a quieter reflective bridge, fuller final chorus, and long bell-and-guitar outro."
    },
    "central_narrative": "Over ordinary days the siblings unlock, clean, and reopen their family shop, then make room for a sewing neighbor and a young musician. The last image holds on the open room after the crowd has settled.",
    "visual_style": "Observational 35mm-style cinematic realism with poetic attention to hands, objects, thresholds, and practical labor; restrained expressions and natural anatomy.",
    "art_direction": "No polished makeover. Keep worn timber, dust, small paint repairs, unmatched chairs, real craft materials, and a slightly imperfect facade.",
    "lighting": "Cool winter daylight and shadow at the beginning; amber working bulbs and blue dusk for the first opening; mixed daylight and practical warmth with visitors; soft late afternoon for the ending.",
    "palette": "Faded cream, dusty blue, honey-brown wood, rust, indigo, and muted plum; warmth grows while cool street tones remain.",
    "motifs": ["brass key", "missing patch on faded signboard", "blue paint tin", "old buttons", "tiny door bell", "working ceiling bulb", "one spare chair", "open blue door"],
    "characters": {
        "Leah": {"description": woman, "continuity": "Same face, low-tied dark curls, rust cardigan, cream shirt, jeans, brass key cord throughout."},
        "Sam": {"description": man, "continuity": "Same face, short wavy hair, stubble, indigo work shirt, charcoal trousers throughout."},
        "Sewing visitor": {"description": guest, "continuity": "Same silver bun, plum coat and wooden sewing box whenever visible."},
        "Young musician": {"description": boy, "continuity": "Same close curls, moss raincoat and guitar case whenever visible."}
    },
    "environments": {
        "shop exterior": shop + " Pavement, neighboring storefront silhouettes and overcast ordinary street; no legible signage.",
        "shop interior": shop + " Light from the front window to camera left, counter at back right, two mismatched tables, movable chairs.",
        "threshold": shop + " Always show the same blue door, brass bell and front window relationship."
    },
    "beginning": "The locked shop and its unfinished sign preserve a quiet family history.",
    "development": "The siblings choose use over perfection and welcome the first visitors.",
    "climax": "The bell rings as people finally enter during the final chorus.",
    "resolution": "An occupied room still leaves one chair open for whoever comes next.",
    "identity_method": "Repeat exact descriptions in every relevant prompt. Built-in image generations are independent unless a reference image is explicitly supplied; visual continuity is reviewed but cannot be guaranteed."
}

# Timings use measured WAV duration and LRC anchors. Unanchored cut points are director estimates.
rows = [
    (0,14.06,"Intro","rolling shutter, guitar","Establish the shuttered family shop","quiet anticipation",[],"shop exterior","street-level wide, facade small in frame","cold overcast morning","The closed cream shopfront on an ordinary quiet high street, blue door behind a half-raised old shutter; faded blank signboard with one clean missing patch. A faint amber glow in a neighboring window, no people yet.","slow lateral track"),
    (14.06,21.05,"Verse 1 - Leah","sign / blue paint","Introduce a shared unfinished task","affectionate uncertainty",["Leah","Sam"],"shop exterior","low medium two-shot across paint tin","cool daylight, muted blue","Leah holds an old wooden step ladder while Sam carries a small open tin of blue paint below the shop's faded signboard; they exchange a practical half-smile, not a posed portrait.","slow upward tilt"),
    (21.05,28.30,"Verse 1 - Leah","step ladder / winter key","Cross the threshold of memory","hesitation",["Leah","Sam"],"threshold","close-up on key and hands, faces soft behind","thin winter daylight","Leah's brass key turns in the reluctant old blue door lock, Sam steadying the ladder behind her; the tiny bell hangs above, motionless. Focus on hands and weathered metal.","gentle push in"),
    (28.30,32.00,"Verse 1 - Leah","buttons / calendar","Show the untouched past","tender recognition",["Leah"],"shop interior","overhead detail of opened drawer","cool window shaft through dust","A shallow drawer of mismatched old buttons opens beneath Leah's hand; an old calendar hangs out of focus in the back, dates illegible. Dust in the window light, no invented family portraits.","slow overhead drift"),
    (32.00,37.22,"Verse 2 - Sam","could rent it / maybe","Show a possible ordinary exit","pragmatic doubt",["Leah","Sam"],"shop interior","medium side-profile two-shot across counter","neutral cold daylight","Sam and Leah stand on opposite sides of the worn counter, considering the bare space; Sam gestures toward the window, Leah listens with a small uncertain nod. Empty room surrounds them.","restrained side dolly"),
    (37.22,42.01,"Verse 2 - Sam","little table in dust","Make the first shared idea visible","creative spark",["Sam","Leah"],"shop interior","extreme close-up on dusty countertop","single beam of daylight","Sam's fingertip draws a simple rectangle and two tiny chair marks in the dust of the old counter while Leah's sleeve enters the edge of frame; natural fingers, no written words.","micro push in"),
    (42.01,46.62,"Verse 2 - Sam","lights / cold sink","Discover the room still works","surprised possibility",["Sam"],"shop interior","deep-focus medium from back corner","one warm bulb in cool room","Sam reaches up to a wall switch; one humble ceiling bulb glows above the still dusty shop while the old sink and cold tap sit in foreground. No magical transformation.","tilt from tap to bulb"),
    (46.62,51.61,"Verse 2 - Sam","sheet / both doors","Turn intention into work","purposeful",["Leah","Sam"],"shop interior","wide from rear toward street","blue daylight and first amber bulb","The siblings pull a clean but rumpled cream sheet across the old counter and swing both front doors open; late daylight reaches deep into the scuffed room, dust still present.","slow dolly toward doorway"),
    (51.61,58.70,"Chorus 1","leave the light on / somebody might come","Invite an unknown visitor","vulnerable hope",[],"threshold","reverse wide from street into room","blue dusk outside, amber bulb inside","The open blue doors frame an empty illuminated front room; a single spare wooden chair is visible just inside, with the brass bell above. The shop is welcoming but nobody has arrived.","slow forward track"),
    (58.70,65.81,"Chorus 1 / instrumental","we'll make something, you and me","Show collaboration before audience","self-sufficiency",["Leah","Sam"],"shop interior","medium over-shoulder from behind Leah","warm practical light","Leah and Sam sit across a mismatched table cutting cloth and repairing a small wooden frame together; ordinary concentration, no visitors, the open doorway blurred behind them.","gentle side drift"),
    (65.81,74.09,"Chorus 1","let the front room breathe / one more chair","Make space a visual promise","openness",["Leah"],"shop interior","high wide with generous floor space","warm light fading to blue at window","Leah moves an unmatched wooden chair away from the wall to leave an easy place at the table; much of the front room remains empty and breathable, open doorway at frame edge.","slow crane down"),
    (74.09,81.42,"Chorus tail / Verse 3 entry","where the shop used to be / sewing box","Prepare the first arrival","expectancy",["Sewing visitor"],"shop exterior","low detail through front window","soft overcast afternoon","A well-used wooden sewing box enters the frame in the older woman's hands as she approaches the same blue door; focus on box, bell and reflected shop window, her face only partly visible.","gentle lateral slide"),
    (81.42,90.78,"Verse 3 - Leah","woman / boy with half a song","Introduce two distinct needs","welcoming",["Leah","Sewing visitor","Young musician"],"threshold","medium diagonal three-shot","warm interior against soft street gray","Leah holds the blue door for the older woman with a wooden sewing box; a shy boy with a battered guitar case waits just behind. The visitor is welcomed without ceremony; same tiny bell above.","small push through doorway"),
    (90.78,98.52,"Verse 3 - Leah","made a place / moved tables","Adapt the room to its people","active care",["Leah","Sam","Sewing visitor","Young musician"],"shop interior","high corner wide of rearrangement","mixed daylight and warm bulb","Leah and Sam shift mismatched tables so the older woman can set down her sewing box and the boy can open his guitar case; ordinary collaborative motion, no crowd or stage.","slow overhead arc"),
    (98.52,108.73,"Verse 4 - Sam","empty days / until ten / missing sign","Accept uneven attendance","patient resilience",["Sam"],"shop interior","long wide from rear, solitary figure","blue evening with one amber bulb","On a quieter day Sam sits at a worktable repairing a loose chair while the rest of the room is empty; the same imperfect sign is seen through the front glass. Nothing feels abandoned.","slow pull back"),
    (108.73,115.77,"Chorus 2","leave the light on / nobody comes","Stay open despite uncertainty","steadfast",["Leah","Sam"],"shop interior","intimate hand detail at worktable","soft amber pools in blue dusk","Leah's hands sort old buttons into a small dish while Sam's hands smooth wood on the table beside her; the open chair remains empty nearby, suggesting making together when no one visits.","slow side track"),
    (115.77,122.92,"Chorus 2 / instrumental","make something, you and me","Show an object taking shape","quiet joy",["Leah","Sam"],"shop interior","low medium through legs of chairs","warm practical with blue window","Through the legs of mismatched chairs, Leah and Sam fit a simple hand-sewn cushion onto the spare chair; hands and work matter more than smiles. No magical renovation.","low gentle push"),
    (122.92,131.22,"Chorus 2","front room breathe / one more chair","Show room for possibility","calm generosity",["Sewing visitor","Young musician"],"shop interior","layered wide across two tables","gentle late afternoon sun and amber bulb","The older woman stitches at one table, the boy quietly tests a chord at another; an unoccupied chair sits between their activities. A breathable shared room, no performance stage.","slow lateral pan"),
    (131.22,138.45,"Chorus tail / bridge approach","where the shop used to be","Reveal continuity with the old shop","gratitude",["Leah","Sam"],"shop interior","close profile with old counter in foreground","muted warm afternoon","Leah and Sam look at the room from behind the unchanged worn counter; sewing and music continue in soft background, the old drawer remains in place. Their expressions register a small earned surprise.","restrained push in"),
    (138.45,151.22,"Bridge","new name / new floor / open door","Realize perfection was never required","clarity",["Leah","Sam"],"threshold","symmetrical interior wide toward door","clear daylight crossing worn floor","Leah stands by the blue door while Sam holds it wide; the scuffed original floor and faded sign remain visible, visitors' chairs beyond. The open threshold is the decision, not a makeover.","slow track toward daylight"),
    (151.22,156.21,"Bridge to final chorus","open up the door","Hold the decisive threshold","expectant release",[],"threshold","extreme close-up of brass bell and blue door edge","bright warm doorway light","The little brass bell suspended above the already open blue door, caught at the instant before it rings; beyond it a softly blurred ordinary passerby approaches. No readable text.","micro tilt to bell"),
    (156.21,165.78,"Final chorus","someone's coming / bell / voices","Let the welcome become audible visually","communal delight",["Leah","Sam","Sewing visitor","Young musician"],"shop interior","wide from front corner facing entrance","sunlit doorway, warm practicals","A few neighbors enter the modest room as the small bell swings; Leah and Sam make space while the older woman and boy remain at their tables. Natural small gestures and settling voices, no large crowd.","gentle inward dolly"),
    (165.78,180.00,"Final chorus / outro entry","no need to hurry / one more chair","Give the room its unhurried rhythm","belonging",["Leah","Sam","Sewing visitor","Young musician"],"shop interior","high three-quarter wide with spare chair foreground","honey daylight and soft amber","People sew, listen and talk across two modest tables; Leah carries an extra wooden chair into the foreground while Sam gives the boy room to strum. Diverse ages, understated warmth, not posed for camera.","slow overhead drift"),
    (180.00,duration,"Outro","door bell and guitar tail","End with a continuing invitation","peaceful openness",[],"shop interior","very wide static from back counter","deepening blue hour, steady amber bulb","The same room after the movement settles: worn counter and old button drawer foreground, two tables with a few neighbors quietly making things, open blue doors beyond, brass bell overhead, and one clearly empty chair near the entrance. The missing patch on the faded sign is glimpsed outside. Leave breathing space and a lived-in afterglow.","near-imperceptible push")
]

assert len(rows) == 24
assert abs(duration - 212.0) < 0.01
style = "Observational 35mm cinematic realism, subtle film grain, natural skin and anatomy, 16:9 landscape intended for 1920x1080 video, no text, captions, logos, watermarks, or legible signs."
scenes = []
for i, (start, end, section, anchor, purpose, emotion, people, place, framing, light, action, movement) in enumerate(rows, 1):
    refs = " ".join(concept["characters"][p]["description"] for p in people)
    prompt = f"{action} Environment continuity: {concept['environments'][place]} Character continuity: {refs or 'No foreground character.'} Camera: {framing}. Lighting: {light}. {style}"
    scenes.append({"number": i, "section": section, "lyric_anchor": anchor,
                   "narrative_purpose": purpose, "emotion": emotion, "characters": people,
                   "environment": place, "framing": framing, "lighting_palette": light,
                   "image_prompt": prompt, "camera_movement": movement,
                   "start_seconds": round(start, 3), "end_seconds": round(end, 3),
                   "duration_seconds": round(end-start, 3),
                   "timing_note": "LRC anchor" if start in {14.06,28.30,32.00,37.22,42.01,46.62,51.61,65.81,81.42,98.52,108.73,122.92,138.45,151.22,156.21,165.78} else "director estimate between LRC anchors"})

def write(name, obj):
    (SONG / name).write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

write("visual-concept.json", concept)
write("storyboard.json", {"audio": str(AUDIO.relative_to(SONG)).replace("\\", "/"),
                          "duration_seconds": duration,
                          "timing_source": "Measured PCM WAV duration and LRC lyric starts; intervening and outro cuts are director estimates, not beat detections",
                          "scenes": scenes})
write("generation-manifest.json", {"provider": "OpenAI built-in image_gen", "model": "not exposed by built-in tool",
                                   "parameters": {"aspect_ratio_target": "16:9", "delivery_size": [1920,1080], "prompt_source": "storyboard.json", "reference_conditioning": "none initially"},
                                   "costs": {"actual_usd": None, "note": "Built-in tool does not expose per-image charges"},
                                   "status": "planned", "image_count": 0,
                                   "scenes": {str(i): {"file": f"images/scene-{i:02}.png", "status": "planned", "attempts": 0} for i in range(1,25)}})
print(f"Planned {len(scenes)} scenes covering {duration:.3f} seconds")
