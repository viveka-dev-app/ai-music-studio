"""Create the hand-directed, lyric-timed storyboard for Almost Said Yes."""
from __future__ import annotations

import json
import math
import wave
from array import array
from pathlib import Path

from ai_music_studio.media import existing_media

ROOT = Path(__file__).resolve().parents[1]
SONG = ROOT / "albums/small-revolutions/01-almost-said-yes"
AUDIO = existing_media(SONG / "output/Almost Said Yes.wav")
with wave.open(str(AUDIO), "rb") as wav:
    duration = wav.getnframes() / wav.getframerate()

woman = ("Mara, a 28-year-old woman with warm olive skin, an oval face, a small beauty mark "
         "beside her left eyebrow, dark brown almond eyes, and shoulder-length dark wavy hair "
         "tucked behind one ear; understated natural makeup. Her cobalt blue tailored jacket "
         "over a cream blouse appears for the interview and train; at home and rehearsal she "
         "wears a faded rust T-shirt, charcoal trousers and the same thin silver ring.")
band = ("Two recurring bandmates in their late twenties: Jo, a Black woman with close-cropped "
        "hair and a moss-green overshirt at the keyboard, and Ellis, an East Asian man with "
        "round glasses and a burgundy sweatshirt at the drums. They are friends and collaborators, "
        "never a romance subplot.")
style = ("Contemporary indie-film photorealism, natural anatomy and restrained expression, "
         "subtle 35mm grain, lived-in textures, 16:9 horizontal cinematic frame, no collage. "
         "Keep faces and wardrobe consistent. No readable text, logos, captions, subtitles or watermarks.")

concept = {
    "title": "Almost Said Yes",
    "language": "English",
    "theme": "Choosing one's own days over an attractive but ill-fitting career move",
    "song_interpretation": {
        "story": "A musician is offered a well-paid job in a riverfront office. On the train home she cannot imagine herself in the life it requires. Her leaking rental and Thursday band practice remind her what she would leave. She sends a courteous refusal, then returns to music with room to choose a future.",
        "narrator": "First-person female lead, portrayed by Mara; the lyrics imply a personal choice, not contempt for the employer.",
        "central_emotion": "Tender uncertainty becoming self-trust and unforced relief",
        "relationships": "Mara and her bandmates are close creative friends; the prospective employer remains an impersonal, respectful presence.",
        "indirect_emotions": "The black train-window reflection expresses alienation; the dripping sink and spare rehearsal room express attachment to an imperfect but self-authored life.",
        "structure": "Sparkling intro; conversational offer and interview; uneasy train pre-chorus; buoyant but ambivalent first chorus; warm instrumental return home; compressed domestic and band verse; trembling refusal; second chorus broadens into acceptance; bare bridge makes room for future change; final chorus and long guitar outro release the tension."
    },
    "central_narrative": "A woman crosses a city between a polished office and her modest music community, then declines a move without closing off her future.",
    "visual_style": "Observational, cinematic indie drama with poetic object details. Avoid dreamlike spectacle; let camera distance and everyday texture carry emotion.",
    "art_direction": "Modern unnamed river city; clean glass and precise geometry at the office, tactile plaster, pipes, amps and warm practical lamps at home and rehearsal. No identifiable brands or legible screens.",
    "palette": "Office: cool slate, river silver, desaturated blue. Home and shop: warm amber, rust, deep teal. Final sequence blends blue and amber in soft daylight.",
    "lighting": "Overcast daylight at the office, reflected dusk on train, warm practical light in the rental and rehearsal shop, honest early morning at the end.",
    "motifs": ["blue jacket", "river and bridge", "black train-window reflection", "drip and circular ripple", "open door or window", "hands choosing and playing"],
    "characters": {
        "Mara": {"description": woman, "continuity": "Same face, hair, silver ring. Blue jacket for interview and commute; rust T-shirt and charcoal trousers at home and rehearsal."},
        "Jo": {"description": "Black woman, late twenties, close-cropped hair, moss-green overshirt, keyboard player; confident but quiet friend.", "continuity": "Appears only at rehearsal; same clothes and instrument."},
        "Ellis": {"description": "East Asian man, late twenties, round glasses, burgundy sweatshirt, drummer; easygoing friend.", "continuity": "Appears only at rehearsal; same clothes and drum kit."}
    },
    "environments": {
        "river office": "Twenty-second-floor modern office with floor-to-ceiling glass, a broad gray river, distant bridge, pale wood desk, slate carpet; no brand signage.",
        "train": "Older commuter train with dark green seats, brushed steel poles, rain-speckled window; city lights reflected at dusk.",
        "rental room": "Small lived-in upper-floor rental: off-white cracked plaster, compact kitchenette with dripping chrome tap, narrow table, guitar case, amber lamp and one large window facing the bridge.",
        "rehearsal shop": "Former repair shop behind the same bridge; teal roller door, dusty front window, scuffed wooden floor, modest drum kit, keyboard, amplifier and cables.",
        "bridge and streets": "Same broad river and old stone arched bridge linking office side to Mara's neighborhood; wet pavement and ordinary storefronts."
    },
    "beginning": "The offer arrives as a plausible opportunity, presented without menace.",
    "development": "The office's attractive order contrasts with a life she cannot picture; home and band practice restore her sense of self.",
    "climax": "She sends a respectful refusal with visibly unsteady hands.",
    "resolution": "The band plays; she sees the bridge and city as possibilities rather than a forced route."
}

# Start/end times use the measured PCM duration and LRC section/line starts.
# Cuts between those anchors are directorial estimates, not detected beats.
rows = [
    (0, 11.01, "Intro", "sparkling guitar", "Establish the two sides of one city", "anticipation", [], "bridge and streets", "high wide", "blue dawn with one amber window", "A broad river and old stone arched bridge before the city wakes; one warm rehearsal-shop window on the near bank, a cool glass office tower beyond. Human-scale urban geography, no foreground person.", "slow descending crane"),
    (11.01, 19.04, "Verse 1", "An offer in my inbox / With a number I had dreamed of", "Let the good offer feel genuinely tempting", "surprised possibility", ["Mara"], "rental room", "overhead medium detail", "soft morning window, warm table lamp", "At the narrow rental-room table, Mara in rust T-shirt holds a phone showing only abstract blurred blocks of light, no readable interface; her other hand rests on a closed guitar case; a modest smile begins, not triumph.", "gentle overhead drift"),
    (19.04, 26.61, "Verse 1", "A desk above the river / And a view from twenty-two", "Visualize the attractive future", "admiration", ["Mara"], "river office", "architectural wide from behind", "cool clear daylight, silver river", "Mara in cobalt jacket stands at the pale wood desk high above the river; the same bridge is small below the glass. Make the view legitimately beautiful and the person slightly small within the precise room.", "slow push toward glass"),
    (26.61, 34.62, "Verse 1", "I wore my good blue jacket / To the call at half past three", "Show her preparing to fit the role", "hope mixed with self-consciousness", ["Mara"], "river office", "intimate mirror close-up", "neutral afternoon side light", "Mara straightens the lapel of her cobalt blue jacket in a quiet office washroom mirror; the thin silver ring and beauty mark visible, reflection natural and singular; no readable clock or signage.", "subtle lateral slide"),
    (34.62, 43.74, "Verse 1", "We think you'll fit here / That sounds like me", "Make the interview respectful yet provisional", "polite uncertainty", ["Mara"], "river office", "medium profile through glass", "even cool daylight", "Mara in blue jacket sits across an out-of-focus interviewer seen only from the shoulder; she offers a courteous half-smile in the same river office. No villainous lighting, no handshake emphasis, no readable documents.", "restrained side dolly"),
    (43.74, 47.80, "Pre-Chorus", "on the train back home / window turning black", "Turn the external view inward", "unease", ["Mara"], "train", "window reflection close-up", "blue dusk and faint carriage amber", "Mara in cobalt jacket by the older commuter-train window; her single face reflected against darkening glass and blurred river lights, her expression thoughtful and still. No duplicated limbs or surreal faces.", "slow rack focus"),
    (47.80, 55.26, "Pre-Chorus", "I tried to picture Monday / couldn't see myself", "Suggest the absent self without literal fantasy", "dislocation", ["Mara"], "train", "long aisle wide", "cool fluorescent and deep window black", "Long symmetrical view down the nearly empty commuter car; Mara sits at the far end in blue jacket, leaving rows of vacant seats between her and camera. The dark window yields no reassuring future image.", "slow pull back"),
    (55.26, 63.33, "Chorus 1", "I almost said yes / It looked so good on paper", "Hold the choice at the edge", "ambivalence", ["Mara"], "rental room", "hand and object close-up", "amber practical against blue evening", "On the narrow table, Mara's silver-ringed hand holds an unsigned plain paper offer with all marks out of focus; her blue jacket lies over a chair, guitar pick beside it. Tension in the hand, not melodrama.", "slow push"),
    (63.33, 70.85, "Chorus 1", "To a life I couldn't name", "Show a route that feels too predetermined", "estrangement", ["Mara"], "bridge and streets", "street-level wide silhouette", "rainy slate twilight", "Mara in blue jacket stands at a pedestrian split by the bridge: cool office tower beyond one route, warm ordinary neighborhood behind the other. She is paused, not choosing yet; wet concrete reflections, no signs or text.", "lateral track"),
    (70.85, 89.04, "Chorus 1 to instrumental", "Nothing wrong with the offer / wanted my own days", "Reframe choice as care for her own time", "quiet recognition", ["Mara"], "rental room", "medium from doorway", "warm tungsten in deepening evening", "Mara returns to the small rental, blue jacket still on, and sees her guitar resting near the slightly dripping sink; one ripple in a cup below the tap. A tender pause before touching the guitar.", "slow doorway push"),
    (89.04, 94.72, "Verse 2", "little room I rent / sink that always drips", "Ground the choice in imperfect reality", "affection without idealization", ["Mara"], "rental room", "low macro detail", "warm lamp and green-blue window spill", "Chrome tap releases one drop toward a worn white sink; in soft background Mara, now in rust T-shirt and charcoal trousers, patches an old guitar case. Off-white cracked plaster, honest clutter, no luxury makeover.", "micro tilt to background"),
    (94.72, 100.94, "Verse 2", "band meets every Thursday / shop behind the bridge", "Introduce her creative community", "belonging", ["Mara", "Jo", "Ellis"], "rehearsal shop", "wide three-shot through dusty front window", "shop amber and blue street dusk", "Inside the former repair shop behind the bridge, Mara in rust T-shirt tunes guitar; Jo at keyboard in moss-green overshirt and Ellis at drums in burgundy sweatshirt and round glasses. Casual setup before playing, cables and teal roller door visible.", "slow inward dolly"),
    (100.94, 104.83, "Verse 2", "I tried to call it growing / didn't want to run", "Show the cost of moving without inventing departure", "conflicted loyalty", ["Mara", "Jo", "Ellis"], "rehearsal shop", "over-shoulder medium", "warm practical bulbs", "From behind Mara's shoulder and guitar neck, Jo and Ellis share a small laugh while adjusting their instruments; Mara watches, moved but composed. Keep all three consistent; this is a normal Thursday, not a farewell.", "gentle over-shoulder push"),
    (104.83, 114.00, "Pre-Chorus 2", "Thank you for your time / read the words out loud", "Show careful authorship of the refusal", "resolve forming", ["Mara"], "rental room", "side-profile medium", "single amber desk lamp", "Mara in rust T-shirt sits at her narrow table rehearsing a courteous message aloud toward an open laptop whose screen is defocused and illegible; guitar and blue jacket visible at opposite edges of frame. Calm, precise breath.", "slow side dolly"),
    (114.00, 121.55, "Pre-Chorus 2", "hands shaking slightly / finally sent it out", "Reach the decision's emotional peak", "vulnerable courage", ["Mara"], "rental room", "extreme close-up of hand", "amber lamp with cool screen glow", "Mara's silver-ringed hand hovers and then rests on a laptop trackpad, slight tension in fingers; her face softly visible beyond, steady rather than crying. Screen is an unreadable soft glow, natural five-finger anatomy.", "tiny push-in"),
    (121.55, 132.02, "Chorus 2", "I almost said yes / life I couldn't name", "Let tension release gradually", "relief arriving", ["Mara"], "rental room", "wide from the window", "first blue dawn mixed with amber lamp", "Mara, still in rust T-shirt, sits on the floor beside her guitar case as early blue light enters the rental window; the laptop is closed, blue jacket over the chair. She exhales, face small in a spacious but modest room.", "slow upward drift"),
    (132.02, 141.05, "Chorus 2", "Nothing wrong with the offer / place", "Respect both paths", "equanimity", [], "bridge and streets", "high wide river geometry", "soft cloudbreak over slate river", "The office tower across the same broad river and the rehearsal shop behind the utilitarian bridge coexist in one continuous city view; neither side villainized. A commuter train crosses in middle distance.", "slow lateral crane"),
    (141.05, 152.48, "Chorus 2", "But I wanted my own days", "Return to active music making", "agency", ["Mara", "Jo", "Ellis"], "rehearsal shop", "low wide near guitar amplifier", "warm shop lamps, rich rust and teal", "Mara plays guitar with Jo at keyboard and Ellis at drums in the same scuffed rehearsal shop; bodies engaged in the music, modest shared joy rather than stage performance. Strong perspective from the amplifier, natural hands.", "slow orbit"),
    (152.48, 160.00, "Bridge", "Maybe I'll go someday / maybe I'll want that view", "Leave future ambition open", "curiosity", ["Mara"], "bridge and streets", "medium rear three-quarter", "overcast morning silver and amber", "Mara in rust T-shirt under an open charcoal coat pauses on the same bridge, looking across the river toward the glass office tower; relaxed posture, open space around her. This is contemplation, not regret or triumph.", "slow forward track"),
    (160.00, 169.40, "Bridge", "a good life for somebody / isn't always good for you", "Make the insight personal", "self-knowledge", ["Mara"], "bridge and streets", "close-up profile with layered depth", "gentle neutral morning light", "Profile of Mara on the bridge, beauty mark and dark wavy hair identifiable; office tower soft behind one shoulder, her neighborhood and teal shop door soft behind the other. A tiny private smile, no tears.", "subtle arc"),
    (169.40, 181.30, "Final Chorus", "I don't think I was foolish / room to choose", "Acknowledge the decision without triumphalism", "earned confidence", ["Mara"], "rehearsal shop", "intimate medium three-quarter", "warm diffuse daylight", "Mara in rust T-shirt finishes a guitar phrase while Jo and Ellis remain softly present behind her; she glances toward the shop's open door with a small, unforced smile. Same instruments and clothing, believable fingers.", "gentle push"),
    (181.30, 195.00, "Final Chorus", "Nothing wrong with the offer / wanted my own days", "Show choice as daily life", "contentment", ["Mara", "Jo", "Ellis"], "rehearsal shop", "high-angle wide from back corner", "late afternoon window glow", "After rehearsal, Mara, Jo and Ellis coil cables and reset chairs in the former repair shop; informal teamwork, ordinary labor, no performance pose. Teal roller door half open to the bridge neighborhood.", "slow crane down"),
    (195.00, 211.00, "Outro", "guitar motif, first phrase", "Carry the motif outside", "possibility", ["Mara"], "bridge and streets", "very wide from opposite bank", "soft blue hour with warm windows", "Mara, small but identifiable by rust shirt and charcoal coat, walks from the rehearsal shop toward the bridge with guitar case in hand; river reflects scattered home lights. No destination is prescribed.", "slow panoramic follow"),
    (211.00, duration, "Outro", "guitar motif and instrumental tail", "End on room to choose", "peaceful openness", ["Mara"], "rental room", "wide static from behind", "fresh morning light, amber lamp switched off", "Back in the same modest rental room, Mara sets the guitar case beside the open window and looks across the river; dripping sink, blue jacket on chair and bridge all quietly visible. She is neither leaving nor trapped. Uncluttered negative space for a lingering final frame.", "locked hold with near-imperceptible push")
]

assert len(rows) == 24
scenes = []
for number, (start, end, section, anchor, purpose, emotion, characters, env, framing, light, action, movement) in enumerate(rows, 1):
    identities = " ".join([woman if c == "Mara" else band for c in characters if c == "Mara" or (c == "Jo" and "Jo" in characters)])
    prompt = (f"{action} Location continuity: {concept['environments'][env]} "
              f"Character identity: {identities} Camera: {framing}. Lighting: {light}. {style}")
    scenes.append({
        "number": number, "section": section, "lyric_anchor": anchor,
        "narrative_purpose": purpose, "emotion": emotion, "characters": characters,
        "environment": env, "framing": framing, "lighting_palette": light,
        "image_prompt": prompt, "camera_movement": movement,
        "start_seconds": round(start, 3), "end_seconds": round(end, 3),
        "duration_seconds": round(end - start, 3),
        "timing_note": "LRC anchor" if start in {11.01, 19.04, 26.61, 34.62, 43.74, 47.80, 55.26, 70.85, 89.04, 104.83, 121.55, 152.48, 169.40} else "director estimate between lyric anchors"
    })

energy_ranges = [
    ("intro", 0, 11.01), ("verse_1", 11.01, 43.74),
    ("pre_chorus_1", 43.74, 55.26), ("chorus_1_and_break", 55.26, 89.04),
    ("verse_2", 89.04, 104.83), ("pre_chorus_2", 104.83, 121.55),
    ("chorus_2", 121.55, 152.48), ("bare_bridge", 152.48, 169.40),
    ("final_chorus", 169.40, 195), ("outro", 195, duration)
]
with wave.open(str(AUDIO), "rb") as wav:
    assert wav.getsampwidth() == 2, "Energy analysis expects 16-bit PCM"
    one_second = wav.getframerate()
    rms = []
    while block := wav.readframes(one_second):
        values = array("h")
        values.frombytes(block)
        rms.append(math.sqrt(sum(value * value for value in values) / len(values)) / 32768)
energy = []
for label, start, end in energy_ranges:
    subset = rms[int(start):max(int(start) + 1, math.ceil(end))]
    mean = sum(subset) / len(subset)
    energy.append({"section": label, "start_seconds": start, "end_seconds": end,
                   "mean_normalized_rms": round(mean, 4)})

def write(name: str, value: dict) -> None:
    (SONG / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

write("visual-concept.json", concept)
write("storyboard.json", {
    "audio": "output/Almost Said Yes.wav", "duration_seconds": duration,
    "timing_source": "Measured PCM WAV duration and LRC lyric starts; intra-section and instrumental cuts are director estimates",
    "audio_analysis": {"method": "One-second normalized RMS over 16-bit PCM; section boundaries from LRC and directorial estimates, not beat detection",
                       "sections": energy},
    "scenes": scenes
})
print(f"Wrote {len(scenes)} continuous scenes over {duration:.3f} seconds")
