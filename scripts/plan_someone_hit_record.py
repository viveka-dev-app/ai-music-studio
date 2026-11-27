"""Write the hand-directed, lyric-timed visual plan for Someone Hit Record."""
from __future__ import annotations

import json
import wave
from pathlib import Path

from ai_music_studio.media import existing_media


SONG = Path(__file__).resolve().parents[1] / "albums/small-revolutions/09-someone-hit-record"
AUDIO = existing_media(SONG / "output/Someone Hit Record.wav")


def save(name: str, data: dict) -> None:
    (SONG / name).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


with wave.open(str(AUDIO), "rb") as wav:
    duration = round(wav.getnframes() / wav.getframerate(), 2)
assert duration == 197.04

people = {
    "singer": "Same male first-person singer, about 29, lean, medium-brown skin, oval face, short wavy black hair, narrow moustache and light stubble; faded rust overshirt over a cream T-shirt, dark jeans, canvas guitar strap, weathered natural-wood acoustic guitar. A small wired microphone on a low stand and a compact battery amplifier belong to his bus-stop setup. His joy is unforced, never showy.",
    "bucket_drummer": "Same child drummer, about 12, slim, deep-brown skin, close-cropped curly hair; cobalt hoodie, dark shorts and scuffed trainers. Plays two different-sized worn plastic buckets with bare hands beside the bus shelter. Keep child age and clothing consistent.",
    "newsstand_woman": "Same woman by the newsstand, about 48, light-brown skin, broad expressive face, dark hair in a loose low bun; mustard cardigan over a dark green blouse, navy skirt. She hums while tending the stand, then joins the chorus without leaving it unattended.",
    "florist": "Same flower seller, about 55, medium-brown skin, stocky build, close silver curls and a neat grey beard; moss-green work shirt, charcoal apron, sleeves rolled. He comes from his flower stall around the near corner carrying a modest bunch of flowers.",
    "camera_stranger": "Same adult passerby with a camera, about 34, dark skin, short cropped hair; slate rain jacket and tan cross-body bag. Holds a small plain camera briefly, then lowers it to listen. No screen content or social-media interface.",
    "driver": "Same bus driver, about 50, warm-brown skin, short greying hair, navy uniform shirt. Remains at the wheel of the one cream-and-deep-blue city bus; observes the music and waits with its doors open.",
    "girl": "Same little girl, about 8, medium-brown skin, round face, two short dark braids tied with plain blue bands; pale yellow jacket, denim trousers and red canvas shoes. She sings with spontaneous confidence beside the buckets; she is distinct from the older child drummer.",
}
places = {
    "stop": "One modest urban bus stop on a mixed-use street in early evening: cream-and-deep-blue city bus route, simple glass shelter, low concrete curb, newsstand immediately beside it, florist around the near corner. Worn paving, practical street lamps, no legible signs or advertising. Keep the geography fixed.",
    "newsstand": "The same newsstand immediately beside the bus shelter: narrow metal counter, stacks of indistinct newspapers and magazines, warm task lamp. The shelter and two bucket drums remain visible across the short pavement. No readable print.",
    "flower_corner": "The same flower stall around the near corner from the bus stop: ordinary buckets of seasonal flowers under a plain awning; the glass shelter and newsstand visible down the street. No readable signage.",
    "bus": "The same cream-and-deep-blue city bus at the established stop, simple folding doors and warm interior lights; driver at the wheel. Its route markings are blank or illegible. Later it turns the same street corner.",
    "street": "The short stretch joining the same bus stop, newsstand and flower corner; early-evening practical lamps, a few waiting commuters, worn pavement and ordinary storefronts. No invented stage or separate concert location.",
}

concept = {
    "song": "Someone Hit Record",
    "language": "English",
    "audio": "output/Someone Hit Record.wav",
    "audio_status": "Only one WAV is present, but metadata.json does not identify or approve a selected master.",
    "duration_seconds": duration,
    "theme": "An accidental street performance becomes a brief community; being there matters more than proving it happened.",
    "interpretation": {
        "story": "A bus is late. A singer plays beside the stop; an older child finds a beat on two buckets, then a newsstand woman and flower seller join in. A stranger's camera makes the singer falter for a moment. He recovers when he hears the group. The bus arrives and the driver holds its doors as some passengers board. A younger girl takes a line beside the drummer. The bus leaves, but the remaining people keep the rhythm alive through the final chorus and clapped outro.",
        "narrator": "The male singer tells this in first person. His attention moves from his own performance to the specific people making it with him.",
        "central_emotion": "Surprised, grounded joy with a brief flash of self-consciousness and a tender awareness that the moment may vanish.",
        "relationships": "The drummer, woman, florist, camera holder, driver, and girl are strangers or familiar street presences in a temporary ensemble. No family or romantic connection is implied.",
        "indirect_emotions": {"camera": "a short fear of performing for an audience instead of with people", "open_bus_doors": "small kindness that grants the song time to finish", "do_not_send_it": "a wish to let the shared sound live before turning it into a post"},
        "cultural_context": "English lyrics specify no country. Use an internally consistent contemporary mixed-use bus-stop neighborhood and ordinary, varied residents without a stereotyped regional costume or landmark.",
        "musical_journey": "Percussion and guitar introduction; additive verse as neighbors enter; first chorus broadens the human frame; second verse brings bus, driver and girl's louder voice; second chorus has a fuller ensemble; percussion break briefly isolates individual hands and faces; final crowd-harmony chorus and long group-clap outro keep motion after the bus departs.",
        "strong_visual_anchors": ["two old buckets discovering the beat", "the camera rising and the guitarist's hands hesitating", "bus doors held open", "the small girl taking the final line", "bus lights turning away while claps remain"],
    },
    "central_narrative": "One continuous bus-stop performance grows outward, wavers under a camera, then finds its strength in the participants; the departing bus does not end the music.",
    "visual_style": "Street-level ensemble cinema with a loose, documentary pulse: believable gestures, occasional handheld imperfection, warm practical lights against blue early evening, moderate 35 mm grain and tactile pavement. Frames widen as more people join, tighten during the camera interruption, and open again for the final chorus.",
    "art_direction": "Weathered guitar, two mismatched buckets, unbranded compact amplifier and wired mic, indistinct newsprint, florist buckets and a single credible city bus. No spectacle, stage lighting, glossy viral-video imagery or improbable crowd size.",
    "palette_and_lighting": "Consistent early-evening cobalt and concrete grey, small pools of amber from the stand and bus, rust from the singer's overshirt, cobalt drummer hoodie, mustard newsstand cardigan, moss florist apron and pale-yellow girl's jacket. Later bus lamps brighten the same street without a time-of-day jump.",
    "motifs": ["hands passing rhythm from guitar to buckets to claps", "the unoccupied curb filling with people", "camera lens first a distraction then visually small", "bus doors as a pause held open", "warm bus lights receding while street rhythm remains"],
    "characters": people,
    "environments": places,
    "beginning": "Late bus, isolated singer and an empty stretch of curb.",
    "development": "Each neighbor adds a distinct sound; the stranger's raised camera briefly breaks the singer's ease.",
    "climax": "The girl takes a line and the crowd sings while the driver holds the bus.",
    "resolution": "The bus turns away; the camera is lowered and the people still at the stop clap through the final decay.",
    "continuity_method": "Repeat full identity and location descriptions in every relevant prompt. Review an early ensemble frame and reuse it as reference if the selected generator permits. Without reference conditioning, exact face continuity cannot be guaranteed.",
    "image_rules": "24 final 16:9 landscape PNGs for a 1920x1080 video. Natural hands, anatomy and expressions. No readable text, route numbers, captions, subtitles, logos, watermarks or collage.",
}

# Start/end times use LRC vocal anchors where available. Cuts elsewhere are estimates.
# Each row: bounds, section, lyric, purpose, emotion, cast, place, frame, light, action, movement.
shots = [
    (0, 14, "Intro", "percussion and guitar", "Locate the stop before the performance gathers", "expectant everyday calm", [], "stop", "high wide from across the street", "cobalt dusk and small practical amber", "A bus shelter, adjacent newsstand and flower corner share one clear geography; a few commuters wait, with an empty length of curb where the music will start.", "slow lateral drift"),
    (14, 27.37, "Intro", "guitar and percussion lead-in", "Establish the singer's improvised setup", "unguarded concentration", ["singer"], "stop", "low medium close from guitar height", "cool street light on wood and rust cloth", "The singer settles his weathered acoustic guitar beside the shelter, compact amp and mic stand close to the curb; no crowd is arranged around him yet.", "gentle push toward strumming hand"),
    (27.37, 34.47, "Verse 1", "The bus was twenty minutes late / I played to pass the time", "Turn a delay into an invitation", "light improvisation", ["singer"], "stop", "long side profile with empty roadway", "blue evening and newsstand lamp", "He sings into the small mic while strumming; a broad empty lane and waiting commuters convey the missing bus without a clock or sign.", "measured side tracking"),
    (34.47, 41.19, "Verse 1", "A kid with two old buckets / Found a beat beneath my rhyme", "Introduce the first answering rhythm", "delightful discovery", ["bucket_drummer", "singer"], "stop", "ground-level close-up on mismatched buckets and hands", "amber edge light on cobalt hoodie", "The older child crouches by two old buckets, bare palms finding a syncopated beat; the singer's guitar and shoe remain at the edge, anchoring their new connection.", "small handheld rise"),
    (41.19, 49.05, "Verse 1", "A woman by the newsstand / Started humming out the tune", "Add a voice without making a formal performer", "private pleasure becoming shared", ["newsstand_woman", "singer"], "newsstand", "three-quarter medium portrait through stacked papers", "warm task lamp against cool pavement", "The woman tends her counter and quietly hums; beyond the stand, the singer and bucket child are visible by the shelter. All printed surfaces remain unreadable.", "rack focus from papers to her face"),
    (49.05, 56.57, "Verse 1", "The man who sells the flowers / Came around the corner too", "Complete the first four-person ensemble", "curious warmth", ["florist", "singer", "bucket_drummer"], "flower_corner", "wide diagonal corner view", "moss and muted flower colors in blue dusk", "The florist comes around his awning with a small bunch of flowers, pausing as the bus-stop rhythm reaches him; the drummer and singer occupy the far end of the same street.", "soft pan around corner"),
    (56.57, 60.40, "Pre-Chorus", "Nobody had a ticket / Nobody had a plan", "Show the gathering's spontaneity", "growing possibility", ["singer", "bucket_drummer", "newsstand_woman", "florist"], "stop", "overhead oblique ensemble wide", "balanced street blue and practical amber", "The four people form a loose accidental semicircle around the two buckets; commuters still wait naturally, with no stage, tickets or choreographed audience.", "slow descending crane suggestion"),
    (60.40, 64.40, "Pre-Chorus", "A stranger raised a camera / And I nearly lost my hands", "Make the recording a fleeting interruption", "self-conscious hesitation", ["camera_stranger", "singer"], "stop", "tight over-camera shoulder toward singer's hands", "cool lens glint and muted warmth", "A passerby lifts a small camera in the foreground. Behind it, the singer's strumming hand hovers for one uncertain beat and his face tightens slightly; no screen or flash.", "brief arrested push"),
    (64.40, 71.95, "Chorus 1", "Someone hit record / I forgot the camera / The whole street found a key", "Return attention to the people singing", "release and shared joy", ["singer", "bucket_drummer", "newsstand_woman", "florist", "camera_stranger"], "stop", "wide from behind singer's shoulder", "warm voices in cobalt street dusk", "The singer turns back toward the bucket drummer and humming woman; florist joins at the edge, while the camera holder becomes small within the listening crowd. The group feels improvised, not staged.", "arc gently around ensemble"),
    (71.95, 80.40, "Chorus 1", "Don't send it yet / Let the last note run / Where everybody comes in", "Let the first chorus breathe", "protective delight", ["newsstand_woman", "florist", "bucket_drummer", "singer"], "street", "intimate layered medium shot through shoulders", "lamp-lit faces, deep blue background", "The woman's hum, florist's tentative clap and child's bucket beat overlap around the singer; an unhurried held gesture conveys a note left to ring, with no phone or posting interface.", "slow pull back into layered space"),
    (80.40, 90.30, "Verse 2", "The bus rolled to the stop", "Bring the delayed bus into the same geography", "surprise and momentum", ["singer", "bucket_drummer", "driver"], "bus", "low wide with bus entering from right", "headlights softened by evening air", "The same cream-and-blue bus rolls to the shelter; the singer and drummer remain at their established curb positions while the driver looks toward the sound.", "tracking with bus arrival"),
    (90.30, 95.50, "Verse 2", "Half the crowd got on / The driver held the doors", "Show a small act of patience", "human generosity", ["driver", "singer", "newsstand_woman"], "bus", "interior-to-exterior view through open doors", "warm bus interior framing blue street", "A few commuters board. At the wheel, the driver holds the folding doors open as the singer and woman remain visible outside; boarding is ordinary and unhurried.", "subtle doorway hold"),
    (95.50, 101.41, "Verse 2", "A little girl sang louder / I made room beside the buckets", "Introduce the girl's bold entry", "uninhibited courage", ["girl", "bucket_drummer", "singer"], "stop", "eye-level medium three-shot", "pale yellow jacket against blue shelter", "The little girl steps into the space the singer makes beside the older bucket drummer; she sings brightly while he keeps the rhythm. They remain visibly different children.", "gentle lateral move to reveal her"),
    (101.41, 106.68, "Verse 2", "And she took the final line", "Give the child the foreground without spectacle", "joyful confidence", ["girl", "singer", "bucket_drummer"], "stop", "close-up from child's eye height with adults soft behind", "soft amber on face, restrained cobalt", "The girl sings her line with believable open-mouthed effort; the singer smiles and leans his mic toward her while the two buckets remain in the lower frame. No oversized performance pose.", "small forward glide"),
    (106.68, 114.18, "Chorus 2", "Someone hit record / The whole street found a key", "Show the fullest natural ensemble", "collective exhilaration", ["singer", "bucket_drummer", "newsstand_woman", "florist", "girl", "driver"], "bus", "high wide from bus-window perspective", "bus amber spilling onto cobalt street", "Through an open bus window, the small group at the curb sings and claps together; the driver is a partial foreground silhouette. Keep the gathering human scale, no concert crowd.", "slow window-side drift"),
    (114.18, 123.04, "Chorus 2", "Don't send it yet / Let the last note run / Where everybody comes in", "Center listening rather than recording", "savoring presence", ["camera_stranger", "newsstand_woman", "girl", "singer"], "street", "medium close from behind lowered camera", "amber faces amid deepening blue", "The stranger's camera hangs lowered at waist level while the girl, woman and singer carry the phrase behind it; the device is an object in the scene, not its subject.", "rack focus from camera to singers"),
    (123.04, 130.63, "Bridge", "Maybe it goes nowhere / Maybe somebody shares", "Allow uncertainty about the recording", "reflective, still warm", ["camera_stranger", "florist"], "flower_corner", "quiet two-plane detail composition", "cool blue flower shadows and amber bokeh", "The florist's open hand keeps a soft clap in the foreground; beyond, the camera holder listens with camera lowered. Indistinct flowers keep the corner recognizable.", "nearly still handheld hold"),
    (130.63, 137.35, "Bridge", "But I was standing in it / I know who else was there", "Remember exact people, not a viral abstraction", "grateful recognition", ["singer", "bucket_drummer", "newsstand_woman", "florist", "girl"], "stop", "close ensemble from inside their loose circle", "natural amber skin light and blue edge", "A shared glance connects the singer, older drummer, newsstand woman, florist and younger girl as their hands keep time; faces are distinct and unposed, the bus still beside them.", "slow circular move"),
    (137.35, 144.92, "Final Chorus", "Someone hit record / The bus lights turned the corner", "Let the bus leave without ending the scene", "bittersweet lift", ["driver", "singer", "girl", "bucket_drummer"], "street", "long street-level rear wide", "receding bus lamps against cobalt", "The bus turns the established corner, warm rear lamps receding. In near silhouette at the stop, the singer, girl and drummer remain together in rhythm.", "pan from bus back to curb"),
    (144.92, 150.82, "Final Chorus", "Don't send it yet / Let the last note run", "Keep the performance alive after departure", "free, communal resolve", ["singer", "bucket_drummer", "newsstand_woman", "florist", "girl"], "stop", "front wide with generous street space", "newsstand lamp and street lamps, no bus", "The same five people continue the rhythm after the bus has gone: guitar, buckets, small claps and singing. The empty lane now makes their persistence visible.", "slow dolly backward"),
    (150.82, 160, "Final Chorus to Outro", "Tonight we're in the song", "Resolve the camera dilemma through action", "contented immediacy", ["camera_stranger", "singer", "girl"], "stop", "hands-and-faces medium detail", "warm practical edge light", "The camera holder lets the device rest against the tan bag and joins a clap; the singer and little girl are in the same plane, still engaged with each other rather than the lens.", "small tilt from lowered camera to hands"),
    (160, 173, "Outro", "group claps", "Follow rhythm across different hands", "playful endurance", ["bucket_drummer", "newsstand_woman", "florist"], "newsstand", "low close composition with layered hands", "warm stand lamp, blue street behind", "The older child's palms answer the two buckets; the newsstand woman and florist clap slightly off the beat beside the stand. Show anatomically sound hands, not a choreographed line.", "short rhythmic side track"),
    (173, 185, "Outro", "group claps continue", "Reveal the modest scale of the shared moment", "affectionate afterglow", ["singer", "bucket_drummer", "newsstand_woman", "florist", "girl", "camera_stranger"], "street", "high wide from newsstand awning", "small amber pools within blue evening", "The six people form a loose cluster by the shelter on an otherwise ordinary street; the flower corner and empty road remain legible, the camera no longer raised.", "slow lift and widen"),
    (185, 197.04, "Outro", "final claps and instrumental decay", "End on people still present after the recorded song", "open, unforced joy", ["singer", "bucket_drummer", "newsstand_woman", "florist", "girl"], "stop", "wide from opposite curb with deep negative space", "steady practical lamps and cobalt night air", "The guitarist lowers his pick hand as the last sound hangs; the older drummer, woman, florist and girl remain near him, sharing a small laugh and listening to the tail of the moment. The bus is gone; no one poses for a camera.", "very slow pull away"),
]

assert len(shots) == 24
assert shots[0][0] == 0 and shots[-1][1] == duration
assert all(a[1] == b[0] for a, b in zip(shots, shots[1:]))

scenes = []
for number, (start, end, section, lyric, purpose, emotion, cast, location, frame, light, action, movement) in enumerate(shots, 1):
    identities = " ".join(f"{name}: {people[name]}" for name in cast)
    prompt = (
        f"Use case: photorealistic-natural. Asset: one 16:9 cinematic film still for a 1920x1080 music video. "
        f"Scene: {action} Location continuity: {places[location]} "
        f"Character continuity: {identities if identities else 'No featured recurring character; use ordinary incidental commuters only.'} "
        f"Camera and framing: {frame}. Lighting and palette: {light}. "
        "Street-level documentary ensemble cinema, tactile 35 mm grain, credible human anatomy and hands, lived-in textures, natural restrained expressions, clear depth and a single coherent frame. "
        "No readable text, route numbers, captions, subtitles, logos, watermarks, collage, generic sunset, stage spectacle or social-media interface."
    )
    scenes.append({
        "number": number, "section": section, "lyric_anchor": lyric,
        "narrative_purpose": purpose, "emotion": emotion, "characters": cast,
        "environment": location, "framing": frame, "lighting_palette": light,
        "image_prompt": prompt, "camera_movement": movement,
        "start_seconds": start, "end_seconds": end,
        "duration_seconds": round(end - start, 2),
        "timing_note": "LRC vocal anchor and director-estimated cut" if start in {27.37, 34.47, 41.19, 49.05, 56.57, 60.40, 64.40, 71.95, 80.40, 90.30, 95.50, 101.41, 106.68, 114.18, 123.04, 130.63, 137.35, 144.92, 150.82} else "director estimate within measured WAV duration",
    })

save("visual-concept.json", concept)
save("storyboard.json", {
    "audio": "output/Someone Hit Record.wav",
    "duration_seconds": duration,
    "timing_source": "Measured PCM WAV duration and LRC vocal anchors; individual cuts and instrumental sections are director estimates, not beat-detected",
    "scenes": scenes,
})
manifest = {
    "song": "Someone Hit Record",
    "provider": "OpenAI built-in image generation tool (planned)",
    "model": "not exposed by built-in tool",
    "parameters": {"prompt_source": "storyboard.json image_prompt", "requested_aspect_ratio": "16:9", "delivery_size": [1920, 1080], "delivery_transform": "aspect-preserving crop or padding, then resize; never distort", "transparent_background": False},
    "generation_status": "planned; no image-generation calls made; selected master approval unconfirmed",
    "image_count": 0, "requested_image_count": 24,
    "costs": {"actual_usd": None, "estimated_usd": None, "note": "Built-in image tool does not expose billing or per-image prices"},
    "scenes": {str(i): {"file": f"images/scene-{i:02}.png", "status": "planned", "attempts": 0} for i in range(1, 25)},
}
if not (SONG / "generation-manifest.json").exists():
    save("generation-manifest.json", manifest)
