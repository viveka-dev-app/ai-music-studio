"""Create the lyric-timed visual plan for Exit Interview without provider calls."""
from __future__ import annotations

import json
import math
import wave
from array import array
from pathlib import Path

from ai_music_studio.media import existing_media

ROOT = Path(__file__).resolve().parents[1]
SONG = ROOT / "albums/small-revolutions/03-exit-interview"
AUDIO = existing_media(SONG / "output/Exit Interview.wav")

with wave.open(str(AUDIO), "rb") as wav:
    duration = wav.getnframes() / wav.getframerate()
    assert wav.getsampwidth() == 2, "Expected 16-bit PCM for energy analysis"
    rate = wav.getframerate()
    rms = []
    while block := wav.readframes(rate):
        samples = array("h")
        samples.frombytes(block)
        rms.append(math.sqrt(sum(v * v for v in samples) / len(samples)) / 32768)

assert abs(duration - 200) < 0.01

identity = {
    "Daniel": "Daniel, the departing employee and first-person male narrator, early thirties, medium brown skin, lean build, long oval face, straight dark eyebrows, short dark wavy hair, clean shaven; faded navy overshirt over an off-white T-shirt, dark work trousers, worn brown watch. Restrained expression, never theatrical.",
    "Leah": "Leah, the interviewer, woman in her early forties, light olive skin, compact build, softly square face, short dark curly hair with a little grey at the temples; charcoal jacket over a pale blue blouse, small silver stud earrings. Attentive and professionally composed, not a villain.",
    "Ruth": "Ruth, the receptionist remembered by Daniel, woman in her fifties, deep brown skin, full cheeks, kind direct eyes, dark hair with a silver streak in a low bun; muted green cardigan over a cream blouse. Ordinary warmth, no saintly glow.",
}
places = {
    "interview_room": "Modest modern office meeting room: off-white walls, scratched pale wood table, two mismatched grey chairs, a broad-leaf plant by the window, paper coffee cups, analog wall clock, venetian blinds. Same layout each return.",
    "reception": "Same company's lived-in reception area: worn teal counter, practical lamps, scuffed floor, small pinboard with all writing too soft to read, corridor to the work floor. Never a luxury lobby.",
    "work_floor": "Same office work floor: low desks, visible cables, old coffee machine near a kitchenette, fluorescent ceiling panels, tall windows facing an anonymous city street. The night shift is ordinary labor, not a disaster scene.",
    "street": "Unspecified contemporary city outside the same office, bus stop and crosswalk under utilitarian streetlights; no recognizable branding or location claims.",
}
style = ("Observational contemporary indie-film photography with gentle 35mm grain and tactile everyday surfaces; "
         "horizontal 16:9 cinematic frame for a 1920x1080 video. Natural faces, hands and anatomy. "
         "Underplayed emotion. No readable text, typography, logos, captions, subtitles, watermarks, collage or split screen.")

concept = {
    "title": "Exit Interview",
    "language": "English",
    "genre_and_atmosphere": "Angular, dry alternative rock / post-punk indie; conversational verses, blunt rhythmic choruses, half-time bridge and resolving bass outro. 126 BPM is a target in metadata, not a measured tempo.",
    "song_interpretation": {
        "story": "A departing employee arrives with a polished explanation. An interviewer asks what the company could do better. He names the invisible work, cut hours and people who stay late; she briefly stops writing and listens. He leaves without demanding an instant promise, while the people still there remain the moral center.",
        "narrator": "A first-person departing employee, represented by Daniel; his lyrics are direct speech in the exit interview, with memories of the work floor and reception.",
        "central_emotion": "Contained frustration becoming plainspoken courage and sober release.",
        "relationships": "Daniel and Ruth are coworkers whose shared care for the workplace is implied. Leah is the interviewer and listener. No romantic or family relationship is suggested.",
        "indirect_emotions": "A prepared blank page and poised pen show institutional habit; abandoned coffee, a clock and unfinished desks show labor and lost time. The stopped pen marks the moment of actual listening.",
        "cultural_context": "The song gives no city or ethnic setting. The office is a believable, unspecified contemporary workplace, with no borrowed cultural markers or national symbols.",
        "emotional_arc": "Wry composure in the intro and verse; hesitation at the pre-chorus; specific, firm honesty in the chorus; affectionate but painful recollection of Ruth and the work floor; a quieter risk when the interviewer looks up; a half-time appeal for those remaining; a final chorus that asks for time to belong to the workers; departure without a tidy victory.",
    },
    "central_narrative": "One exit interview is intercut with ordinary workplace memories; the camera gradually gives more space and agency to the workers still there.",
    "characters": {name: {"role": role, "reference_description": desc} for (name, role), desc in zip(
        [("Daniel", "narrator / departing employee"), ("Leah", "interviewer"), ("Ruth", "receptionist / coworker")], identity.values())},
    "environments": places,
    "visual_style": "Poetic workplace realism: direct compositions in the interview, tactile observational flashbacks, restrained symbolism through clocks, cups, chairs, hands and doorways.",
    "art_direction": "Ordinary office wear, used furniture, practical tools and small signs of repair. No cinematic destruction, protests or imagined corporate confrontation.",
    "palette_and_lighting": "Meeting room: cool daylight, desaturated blue-grey. Work memories: tired fluorescent cyan, warm desk lamps and sodium street amber. Final images retain cool reality while allowing human warmth in skin tones.",
    "motifs": ["poised then stopped pen", "paper coffee cups and broken coffee machine", "analog clock and reflected time", "work chairs left at night", "threshold between office and outside"],
    "narrative_structure": {"beginning": "Prepared exit script and a courteous interview", "development": "Night-shift memories and Ruth's cut hours make the complaint specific", "climax": "Leah stops writing and Daniel lets his words stand", "resolution": "He asks for the remaining workers' time and names, then leaves them visible in the final frame"},
    "continuity_method": "Reuse the same detailed character and location descriptions in each prompt. No approved reference image exists yet; independent generations cannot guarantee identical faces. Generate and inspect a primary character reference before full generation if the selected service supports image conditioning.",
}

# Start and end times use LRC entry points when possible. Other cuts are directorial estimates.
rows = [
    (0, 13.82, "Intro", "instrumental opening", "Establish the impending interview", "contained unease", ["Daniel"], "street", "wide, office entrance small in frame", "blue-grey morning, one amber interior window", "Daniel pauses outside the ordinary office entrance with an unmarked folder tucked under one arm; commuters continue past him. Give the building no grandeur.", "slow lateral track"),
    (13.82, 21.20, "Verse 1", "She offered me some coffee / And a chair beside the plant", "Introduce courteous procedure", "polite distance", ["Daniel", "Leah"], "interview_room", "wide two-shot from room corner", "cool diffused window light", "Leah offers Daniel a plain paper coffee cup across the scratched table; the broad-leaf plant and mismatched chairs fix the room geography. Neither performs a smile.", "gentle inward dolly"),
    (21.20, 28.22, "Verse 1", "She asked what made me leave / With a pen already in her hand", "Show the prepared question", "subtle pressure", ["Leah"], "interview_room", "tight over-table detail", "cool side light, graphite shadow", "Leah's natural five-finger hand holds a pen ready over an unmarked paper page; her face is softly visible beyond, already expecting the answer. The page contains no writing.", "rack focus from pen to face"),
    (28.22, 35.53, "Verse 1", "I had a speech about my future / About the need to grow", "Reveal the rehearsed answer", "self-protective composure", ["Daniel"], "interview_room", "medium side profile", "flat daylight through blinds", "Daniel sits upright beside the plant with the closed folder across his knees, mouth slightly poised as though repeating a practiced line; the coffee remains untouched.", "slow restrained push"),
    (35.53, 43.78, "Verse 1", "It sounded very tidy", "Expose the gap beneath the script", "uneasy self-awareness", ["Daniel"], "interview_room", "high angle on table and lap", "muted slate with pale wood", "A neat, blank sheet aligned squarely with the table edge while Daniel's worn brown watch and tightened hand betray tension below it; Leah is only a soft shape opposite.", "small downward tilt"),
    (43.78, 47.64, "Pre-Chorus", "What could we do better? / I looked at the clock", "Turn the question toward lived time", "hesitation", ["Daniel", "Leah"], "interview_room", "low angle past wall clock", "cold daylight and clock shadow", "Analog clock sharp above the meeting table; below, Daniel turns his gaze from Leah toward it, while her pen remains ready. Keep clock face free of readable numbers.", "tilt from clock to Daniel"),
    (47.64, 51.18, "Pre-Chorus", "I thought about the night shift / I finally stopped", "Let memory interrupt the script", "recognition", ["Daniel"], "work_floor", "long aisle wide", "fluorescent cyan and dark windows", "Memory of Daniel alone at the far end of the familiar work floor after dark, carrying a stack of ordinary work folders between mostly vacant desks; the city window is black.", "slow pull back"),
    (51.18, 57.90, "Chorus 1", "Fix the hours / Keep the names / Of the people doing all the work", "Make the first direct statement collective", "firm clarity", ["Daniel", "Leah"], "interview_room", "frontal medium across table", "cool room with warmer skin tones", "Daniel leans forward just enough to speak plainly across the table; Leah listens with pen lowered a fraction. The angle gives him a stable, human scale, not a heroic pose.", "measured push in"),
    (57.90, 65.39, "Chorus 1", "Don't call us a family / Then forget who stayed till nine", "Show unseen overtime without a slogan", "worn loyalty", ["Daniel"], "work_floor", "wide from empty kitchenette", "late fluorescent pool, night window", "A few desks still lit at night; Daniel quietly resets a fallen stack of folders near the broken coffee machine while coats hang on empty chairs. The lack of people carries the hour.", "slow pan across chairs"),
    (65.39, 75.96, "Chorus 1 to instrumental", "You asked me why I'm leaving / So I'm telling you this time", "Hold the cost of saying it", "vulnerable resolve", ["Daniel", "Leah"], "interview_room", "reverse medium from behind Leah", "late-day grey through blinds", "Daniel's face visible between Leah's shoulder and the table plant as he continues, composed but unable to retreat into the prepared answer; she has not yet written his words.", "subtle arc around Leah"),
    (75.96, 83.18, "Verse 2", "There was a woman at reception / Who learned everyone's birthdays", "Introduce Ruth as a person", "affection and respect", ["Ruth", "Daniel"], "reception", "medium through corridor doorway", "warm practical lamp in cool office", "Ruth at the worn teal reception counter remembers a coworker's small birthday by handing Daniel a modest homemade cupcake on a plain napkin; a natural casual exchange, no party spectacle.", "gentle doorway push"),
    (83.18, 90.46, "Verse 2", "You cut her Friday hours / And called it a small change", "Show the quiet consequence of reduced hours", "understated hurt", ["Ruth"], "reception", "wide high angle over vacant desk", "thin Friday afternoon light", "Ruth gathers her cardigan and small handbag from the teal counter while the workday continues deeper in the corridor; one empty chair and a partly dark desk show an early departure. No readable schedule or paperwork.", "slow rise"),
    (90.46, 97.73, "Verse 2", "We kept the place together / With the things we couldn't claim", "Show uncredited shared maintenance", "mutual effort", ["Daniel", "Ruth"], "work_floor", "low medium near floor", "tired fluorescent with warm desk lamp", "Daniel crouches to steady a loose cable under a desk while Ruth holds a small lamp to help; two coworkers solving a mundane problem after others have gone, without heroism.", "low lateral slide"),
    (97.73, 105.79, "Verse 2", "A broken coffee machine / A hundred extra days", "Turn equipment into a measure of time", "fatigue with dry humor", [], "work_floor", "extreme close-up with deep background", "hard fluorescent reflection, deep blue window", "The same old coffee machine, visibly patched at one corner, sits idle beside a row of rinsed paper cups; far beyond, small desk lamps remain lit in the dark work floor. No readable brand markings.", "micro push through cups"),
    (105.79, 113.17, "Pre-Chorus 2", "She stopped writing / I let the words stay", "Make listening the emotional pivot", "fragile honesty", ["Leah", "Daniel"], "interview_room", "intimate over-shoulder close-up", "soft neutral window light", "Leah's pen rests flat on the unmarked page; she looks up at Daniel with genuine attention. Daniel's shoulder remains in foreground, his posture still. Avoid apology or sudden conversion.", "rack focus from pen to eyes"),
    (113.17, 119.74, "Chorus 2", "Fix the hours / Keep the names / Of the people doing all the work", "Repeat the plea with worker faces present", "steadier conviction", ["Daniel", "Ruth"], "work_floor", "wide layered through glass", "cyan work light, small amber islands", "Memory of Daniel and Ruth with two indistinct coworkers cleaning up ordinary workstations at shift end; reflections in the glass layer their small efforts, no triumphant group pose.", "slow lateral track"),
    (119.74, 127.14, "Chorus 2", "Don't call us a family / Then forget who stayed till nine", "Expose the mismatch of language and practice", "disappointment", [], "work_floor", "symmetrical deep aisle", "night fluorescent, nearly black glass", "Rows of practical work chairs under fluorescent strips; one chair is occupied only by a coat and a half-finished coffee cup, while a few task lights continue glowing. Silence in the geometry, no slogans.", "slow pull back"),
    (127.14, 138.53, "Chorus 2 to bridge break", "You asked me why I'm leaving / So I'm telling you this time", "Let the interview sit in silence", "earned calm", ["Daniel", "Leah"], "interview_room", "wide static with plant foreground", "silver afternoon and soft human warmth", "Daniel and Leah sit on opposite sides of the same scratched table after his statement, a long unforced pause; untouched cups, plant and clock are all visible. Neither cries or embraces.", "locked hold, tiny push"),
    (138.53, 145.65, "Bridge - half time", "I don't need a perfect answer / Or a promise on the spot", "Avoid a false resolution", "measured openness", ["Leah"], "interview_room", "three-quarter close-up", "gentle desaturated daylight", "Leah sets the pen down beside the plain paper and takes a breath, considering what she heard without making a promise. Her face remains recognizably the same, neither defensive nor redeemed.", "small side dolly"),
    (145.65, 152.74, "Bridge - half time", "Just ask the ones still working / What they're carrying home", "Shift attention to those who remain", "empathy", ["Ruth"], "street", "rear medium at bus stop", "blue dusk, modest amber streetlight", "Ruth waits for a bus after work with a practical tote and cardigan, shoulders tired but upright; the office glows in the distance. The bag is ordinary, not a metaphorical burden made literal.", "slow follow from behind"),
    (152.74, 159.10, "Final Chorus", "Fix the hours / Keep the names / Let the people doing all the work", "Return to the work floor with agency", "solidarity", ["Ruth", "Daniel"], "work_floor", "low wide across desks", "balanced fluorescent and window blue", "At the end of a shift Ruth turns off a task lamp while Daniel stacks the last folders; two coworkers close the day together, framed through the familiar desks and patched coffee machine.", "gentle crane down"),
    (159.10, 166.74, "Final Chorus", "Go home when they say they'll go / Let their lives be more than time", "Visualize a boundary around work", "hope without certainty", ["Ruth"], "reception", "medium from behind the teal counter", "soft amber near doorway", "Ruth slips her handbag over one shoulder and leaves the reception chair empty at the ordinary end of her shift; practical lights are still on for others, and the corridor remains lived in.", "lateral track toward exit"),
    (166.74, 185.00, "Final Chorus to outro", "You asked me why I'm leaving / I told you what I know", "Finish the conversation without victory", "sober release", ["Daniel", "Leah"], "interview_room", "wide doorway frame", "late afternoon blue-grey and warm skin", "Daniel rises from the mismatched chair and leaves his untouched coffee on the table; Leah remains seated, looking at the space he occupied, her pen resting flat. No handshake or dramatic confrontation.", "slow pull through doorway"),
    (185.00, duration, "Outro - bass resolves", "instrumental tail", "Leave the remaining workers in view", "open, unresolved care", ["Daniel", "Ruth"], "street", "very wide from across crosswalk", "blue hour with modest warm office windows", "Daniel walks away from the office toward the edge of frame while Ruth, much farther back, emerges into the same city street after her shift. They need not meet; both have lives beyond the building. Ordinary traffic and generous negative space.", "slow static hold"),
]

assert len(rows) == 24
assert rows[0][0] == 0 and rows[-1][1] == duration
assert all(abs(a[1] - b[0]) < 0.001 for a, b in zip(rows, rows[1:]))

scenes = []
for number, (start, end, section, anchor, purpose, emotion, characters, place, framing, lighting, action, movement) in enumerate(rows, 1):
    references = " ".join(identity[name] for name in characters)
    prompt = (f"{action} Location continuity: {places[place]} Character continuity: {references} "
              f"Camera: {framing}. Light and palette: {lighting}. {style}")
    scenes.append({
        "number": number, "section": section, "lyric_anchor": anchor,
        "narrative_purpose": purpose, "emotion": emotion, "characters": characters,
        "environment": place, "framing": framing, "lighting_palette": lighting,
        "image_prompt": prompt, "camera_movement": movement,
        "start_seconds": round(start, 3), "end_seconds": round(end, 3),
        "duration_seconds": round(end - start, 3),
        "timing_note": "LRC vocal entry" if start in {13.82, 21.20, 28.22, 43.78, 47.64, 51.18, 75.96, 105.79, 113.17, 138.53, 145.65, 152.74} else "director estimate between LRC anchors",
    })

sections = [
    ("intro", 0, 13.82), ("verse_1", 13.82, 43.78), ("pre_chorus_1", 43.78, 51.18),
    ("chorus_1_and_break", 51.18, 75.96), ("verse_2", 75.96, 105.79),
    ("pre_chorus_2", 105.79, 113.17), ("chorus_2_and_break", 113.17, 138.53),
    ("half_time_bridge", 138.53, 152.74), ("final_chorus", 152.74, 185),
    ("outro", 185, duration),
]
energy = []
for label, start, end in sections:
    values = rms[int(start):max(int(start) + 1, math.ceil(end))]
    energy.append({"section": label, "start_seconds": start, "end_seconds": end,
                   "mean_normalized_rms": round(sum(values) / len(values), 4)})

board = {
    "audio": "output/Exit Interview.wav", "duration_seconds": duration,
    "timing_source": "Measured WAV duration and existing LRC vocal starts; intra-section and instrumental cuts are director estimates",
    "audio_analysis": {"method": "One-second normalized RMS over 16-bit PCM; sections from lyrics/LRC and director estimates, not beat detection", "sections": energy},
    "scenes": scenes,
}
manifest = {
    "provider": None, "model": None,
    "parameters": {"target_aspect_ratio": "16:9", "video_output": "1920x1080", "format": "PNG"},
    "costs": {"actual_usd": None, "estimated_usd": None, "note": "No image-generation calls made"},
    "status": "planned; image generation awaiting explicit authorization",
    "image_count": 0, "estimated_spend_usd": 0.0,
    "scenes": {str(i): {"status": "planned", "file": f"images/scene-{i:02}.png"} for i in range(1, 25)},
}

for name, value in (("visual-concept.json", concept), ("storyboard.json", board),
                    ("generation-manifest.json", manifest)):
    (SONG / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

print(f"Planned {len(scenes)} continuous scenes over {duration:.3f} seconds")
