"""Build the reviewed, audio-timed visual plan for Small Revolutions."""

from __future__ import annotations

import json
import wave
from pathlib import Path

from ai_music_studio.media import existing_media


SONG = Path(__file__).resolve().parents[1] / "albums/small-revolutions/10-small-revolutions"
AUDIO = existing_media(SONG / "output/Small Revolutions.wav")

WOMAN = ("Woman narrator, 31, medium-brown skin, oval face, dark almond eyes, "
         "small mole below left eye, shoulder-length dark wavy hair tucked behind one ear; "
         "faded rust-red cotton shirt, charcoal trousers, thin silver hoop earrings")
MAN = ("Man narrator, 34, medium-brown skin, long oval face, deep-set dark eyes, "
       "short black curls, close neat beard; sage-green overshirt over cream T-shirt, "
       "dark jeans, worn brown shoes")
ROOM = ("A modest upstairs room above an unbranded corner shop: cream plaster, "
        "one tall left window, pine table with a scuffed kettle and two mismatched ceramic mugs, "
        "small desk lamp, two wooden chairs, stair door at the rear; same layout whenever revisited")
STREET = ("One lived-in mixed-use neighborhood block: corner shop beneath the upstairs room, "
          "bus shelter across the narrow street, side lane toward the waterfront, plain brick and "
          "plaster shopfronts, practical street lamps; no readable signage")

concept = {
    "title": "Small Revolutions", "language": "English",
    "audio": "output/Small Revolutions.wav", "duration_seconds": None,
    "master_status": "WAV present; metadata.json does not mark a selected or approved master",
    "song_interpretation": {
        "story": "Two first-person voices look back on changes made through small acts: a quiet refusal, a folded plan, learning a bicycle route, and staying with an unfinished song. They gradually share the same upstairs room and neighborhood, then recognize how those ordinary choices gave them somewhere to belong.",
        "narrators": "The female and male singers are two distinct adults. Their duet suggests mutual witness and creative friendship; the lyrics do not establish a romance or family tie.",
        "central_emotion": "Quiet, earned hope with a trace of regret for roads not taken.",
        "relationships": "The two adults become friends and collaborators through listening. A few indistinct neighbors at the bus stop remain background presences.",
        "indirect_emotions": "An untouched train platform and unused phone express the imagined dramatic turning point; an open space beside a chair expresses being heard; a folded paper and worn bicycle show plans changing without failure.",
        "cultural_context": "The English lyrics give no country. Use a consistent unnamed contemporary neighborhood and ordinary mixed-use architecture; avoid assigning an ethnic or ceremonial identity to the narrative.",
        "visual_anchors": ["kettle before boiling", "quiet no at a table", "folded landmarks list beside a beach ticket", "small bicycle route", "lit room above a shop", "unfinished song offered to a listener", "music at the bus stop", "two people laughing at kept small objects"],
        "emotional_arc": "Intro imagines grand change; first two verses reveal private decisions; first chorus opens the street; instrumental gathers the two routes; later verses show creative trust and spoken honesty; bridge accepts imperfect beginnings; final chorus and extended outro settle into shared ordinary life.",
    },
    "central_narrative": "Over one remembered stretch of months, two people make separate small choices that lead to a common upstairs room, then walk home together after a neighborhood evening.",
    "visual_style": "Observational poetic realism with tactile 35 mm grain, restrained performances, practical light, and subtle echoes between domestic objects and street geometry. The frames gradually move from isolated thresholds to shared two-shots.",
    "art_direction": "Plain paper with no readable writing, scuffed metal kettle, chipped cream and blue mugs, old bicycle, folded unprinted ticket, modest shop room. No grand railway departure, stage spectacle, fantasy effects, or sentimental sunset.",
    "palette_and_lighting": "Early memories in cool grey-blue morning and soft tungsten interiors; the shared room in warm lamp amber and faded sage; evening street in cobalt with modest shop-window warmth. Finale retains the same street lights rather than becoming magically brighter.",
    "motifs": ["small circles: kettle rim, bicycle wheel, mug, lamp halo", "doors and thresholds", "folded paper", "two chairs gradually occupied", "the same window as a quiet beacon"],
    "characters": {"woman": {"description": WOMAN, "continuity": "Same face, mole, hair and clothes across present-day scenes; earlier memories use the same outfit to avoid an unmotivated costume change."},
                   "man": {"description": MAN, "continuity": "Same curls, beard, overshirt, trousers and shoes throughout."}},
    "environments": {"upstairs_room": ROOM, "neighborhood": STREET,
                     "woman_kitchen": "Small ground-floor kitchen on the same block, pale blue wall, narrow timber counter, white enamel kettle, cream mug, single window to the lane; this is her earlier private space, distinct from the upstairs room.",
                     "man_flat": "The man's small apartment on the same block: ash-grey wall, narrow drawer under a window, low bed, plain bicycle leaning by the door; the folded plan and beach ticket remain in the same drawer.",
                     "bus_stop": "Plain shelter across from the corner shop, worn concrete bench and street lamp; upstairs room window visible beyond it.",
                     "waterfront_lane": "Quiet lane from the block to a modest waterfront promenade; grey railing and concrete, no tourist landmarks or dramatic beach vista."},
    "beginning": "Separate adults imagine change as an obvious event.",
    "development": "Their modest choices and repeated routes bring them to the room above the shop.",
    "climax": "One offers an unfinished song; both accept imperfect speech and the distance traveled.",
    "resolution": "They walk the familiar street, return to the lit room, and preserve its ordinary objects as evidence of growth.",
    "continuity_method": "Use a reviewed first image of each narrator and the upstairs room as references if the generator supports reference conditioning. Otherwise repeat exact identity and location descriptions in prompts; visual identity remains best-effort.",
    "image_rules": "Exactly 24 landscape PNG frames, 16:9 intent, prepared for 1920x1080 video by aspect-preserving crop or padding. Natural anatomy, believable expression, no readable text, captions, logos or watermarks.",
}

# start, end, section, lyric, purpose, emotion, cast, location, framing, light, scene action, movement
rows = [
 (0,13.80,"Intro","three-note motif","Set up the imagined momentous departure","expectation",[],"neighborhood","wide high angle","cool pre-dawn blue","An almost empty street; one upstairs window is dark while the corner shop and bus shelter wait in stillness. A train line is only a distant ordinary feature, not an event.","slow push in"),
 (13.80,30.96,"Verse 1 female","A phone call in the morning / A train going someplace new","Contrast anticipated change with everyday life","restless anticipation",["woman"],"woman_kitchen","medium profile through doorway","grey morning window light","The woman stands by an unused phone on the narrow counter, looking toward the lane; no call or departure occurs.","gentle lateral drift"),
 (30.96,39.80,"Verse 1 female","While the kettle came to boil","Locate change in a small domestic interval","alert stillness",["woman"],"woman_kitchen","intimate counter-level detail","cool daylight, small amber stove glow","Her hand rests beside the white enamel kettle; a first thread of steam rises, the cream mug still empty. Show a credible hand and kettle, no visible lettering.","slow push in"),
 (39.80,49.50,"Verse 1 female","When I said a quiet no / stayed to hear my own voice","Show a boundary without inventing an antagonist","tentative agency",["woman"],"woman_kitchen","medium frontal with negative space","muted morning blue warming at window","She has set the phone face down and sits at the small kitchen table, shoulders easing after a quiet decision; an empty chair holds the space for her own thought.","locked frame, subtle push"),
 (49.50,58.14,"Verse 2 male","list of landmarks / folded in a drawer / ticket from the beach","Show a revised plan without defeat","wistful acceptance",["man"],"man_flat","overhead drawer detail","soft side daylight","The man's hands fold an unmarked paper beside an old blank beach ticket in the narrow drawer; the bicycle wheel is glimpsed beyond the open door.","slow tilt down"),
 (58.14,67.19,"Verse 2 male","road on two wheels / sang a song too low","Show uncelebrated practice","private courage",["man"],"waterfront_lane","low wide tracking perspective","overcast late afternoon","The man rides a slightly worn plain bicycle along the modest lane, one foot near the pedal as he finds balance; he appears to hum to himself, no audience.","track alongside"),
 (67.19,76.15,"Chorus 1 both","Small revolutions / the quiet kind","Connect their separate routes","recognition",["woman","man"],"neighborhood","wide street-level two-plane composition","cobalt dusk with practical amber","On the same block, the woman descends the shop stair while the man arrives with the bicycle; they notice each other across the narrow street, without a staged greeting.","slow lateral pan"),
 (76.15,85.50,"Chorus 1 both","Nothing changed all at once / look how far we are","First shared direction","gentle possibility",["woman","man"],"neighborhood","rear medium-wide at walking height","early evening blue and amber","They walk toward the corner shop in the same direction with a comfortable gap, the bicycle wheeled between them and the upstairs window ahead.","track behind"),
 (85.50,94.50,"Instrumental","motif expands","Let the recurring circles carry memory","quiet momentum",[],"neighborhood","macro environmental detail","street lamp amber on blue pavement","Rainless street puddle reflecting the upstairs window; the bicycle wheel passes the reflection, briefly making two intersecting circles. No people need be identifiable.","low lateral drift"),
 (94.50,103.27,"Instrumental","motif expands","Move from street to shared room","invitation",["woman","man"],"upstairs_room","wide from stair doorway","warm lamp against cobalt window","The pair enter the modest room above the shop; one chair is pulled out, the desk lamp is on, and the scuffed kettle sits on the pine table. Keep space plain and lived-in.","slow push through doorway"),
 (103.27,112.00,"Verse 3 female","room above a shop / light left on late","Make the room a safe recurring place","belonging",["woman"],"upstairs_room","exterior low angle to tall window","cobalt night, one warm window","From the street, the woman is a small natural silhouette at the tall left window while the room's lamp stays lit; corner shop below, no signs.","slow tilt up"),
 (112.00,119.99,"Verse 3 female","half-done song / stayed to hear the end","Show the brave offering","vulnerability met with attention",["woman","man"],"upstairs_room","over-shoulder medium two-shot","warm desk lamp, soft shadow","The woman quietly plays or hums a fragment with a worn acoustic guitar at the pine table; the man sits in the other chair, listening without applause or performance pose.","gentle push in"),
 (119.99,129.66,"Verse 4 male","speech we didn't finish / words we finally said / music at bus stop","Transfer listening into honest conversation","relief",["woman","man"],"bus_stop","medium side-on through shelter glass","soft street lamp, cobalt dusk","At the plain bus shelter, the man has a folded blank speech paper in one hand and speaks simply to the woman; she listens; distant informal bus-stop music is suggested by a small unfeatured guitar case, no new central performer.","slow slide left"),
 (129.66,138.55,"Chorus 2 both","Small revolutions / different way of walking","Make the chorus physically lighter","shared ease",["woman","man"],"neighborhood","wide low angle from pavement","blue night with practical shop warmth","They cross the familiar street in step, not posed; the bicycle rests near the shop wall and the bus shelter is behind them.","track beside"),
 (138.55,149.41,"Chorus 2 / bridge entry","look how far we are / no perfect first day","Let the past coexist with progress","humble pride",["woman","man"],"upstairs_room","top-down still life with hands","pool of desk lamp amber","Two mismatched mugs, folded unmarked paper and blank beach ticket lie on the pine table; one hand from each narrator reaches for a different mug, ordinary evidence of distance traveled.","slow pull out"),
 (149.41,159.00,"Bridge alternating","No door without a sound / one step I could manage","Show imperfect arrival","courage",["woman"],"upstairs_room","medium from inside at stair door","warm interior against cool stairwell","The woman pushes the familiar stair door open and steps into the room; her expression is calm but still a little uncertain. Keep the room geography fixed.","small backward drift"),
 (159.00,169.00,"Bridge alternating","Then another on the ground / old selves","Echo changed routes without a literal double","reflection",["man"],"neighborhood","low detail of feet and bicycle wheel","cobalt night, warm reflected light","The man's worn shoes take one ordinary step past the parked bicycle; the shadow of the wheel and his moving shadow briefly overlap on paving.","track at ground level"),
 (169.00,173.91,"Bridge both","way we laugh / little things we keep","Release tension through a specific shared joke","unforced joy",["woman","man"],"upstairs_room","intimate medium two-shot","soft tungsten practical","At the table, both notice the battered kettle's lopsided lid and laugh quietly; no broad comedy, no romantic posing.","gentle handheld settle"),
 (173.91,181.00,"Final chorus both","Small revolutions / different way of walking","Show the new ease as choice","grounded hope",["woman","man"],"neighborhood","long lens street wide","cobalt blue and small amber windows","They emerge from the shop doorway and walk past the bus shelter at an unhurried pace, becoming part of the ordinary night.","slow track parallel"),
 (181.00,189.27,"Final chorus both","We can hear them now / look where we are now","Climax in shared perception, not spectacle","quiet fulfillment",["woman","man"],"bus_stop","close two-shot from bench height","street lamp amber, dark blue background","They pause beside the familiar shelter and exchange a small knowing glance as off-frame neighborhood music continues; faces believable, no dramatic embrace.","slow push in"),
 (189.27,201.00,"Outro instrumental","room tone begins","Let the humans leave an inhabited space","contentment",[],"bus_stop","empty environmental wide","same practical night lights","The now empty shelter and the shop's upstairs window share the frame; its warm light stays on after they move off-screen.","locked frame with subtle push"),
 (201.00,213.00,"Outro instrumental","motif decay","Recall a changed plan as kept memory","acceptance",[],"upstairs_room","close still life","warm desk lamp","The blank beach ticket and folded plan rest under the chipped cream mug on the pine table; the scuffed kettle is behind them, never treated as lost dreams.","gentle tilt across table"),
 (213.00,225.00,"Outro instrumental","long room tone","Return to the modest practice route","continuity",[],"neighborhood","wide from the tall window downward","night blue, fixed warm street lamps","View from the upstairs window to the parked plain bicycle and quiet block; a few anonymous passersby move naturally, no dramatic event.","slow pull back"),
 (225.00,237.76,"Outro instrumental","final decay","End on a small ongoing light","settled hope",["woman","man"],"upstairs_room","wide static from stair doorway","desk lamp amber, blue window","The two narrators sit at the two wooden chairs with mugs, comfortable in a pause after the song; the kettle and guitar remain in their established places, the tall window frames the same street.","very slow pull out"),
]


def main() -> None:
    with wave.open(str(AUDIO), "rb") as wav:
        duration = round(wav.getnframes() / wav.getframerate(), 2)
    assert len(rows) == 24 and abs(rows[-1][1] - duration) < .01
    concept["duration_seconds"] = duration
    scenes = []
    previous = 0.0
    for number, row in enumerate(rows, 1):
        start, end, section, anchor, purpose, emotion, cast, location, framing, light, action, movement = row
        assert start == previous and end > start
        previous = end
        identity = "; ".join({"woman": WOMAN, "man": MAN}[person] for person in cast)
        environment = concept["environments"][location]
        prompt = ("Use case: photorealistic-natural. Asset type: 16:9 cinematic music-video frame. "
                  f"Scene: {action} Environment: {environment} "
                  + (f"Characters: {identity}. " if identity else "No prominent characters. ")
                  + f"Composition: {framing}. Lighting: {light}. "
                  "Style: observational 35 mm indie-film poetic realism, tactile textures, natural anatomy, restrained expressions, coherent scene geography. "
                  "No readable text, captions, subtitles, logos, watermarks, collage, extra limbs, or exaggerated melodrama.")
        scenes.append({"number": number, "section": section, "lyric_anchor": anchor,
                       "narrative_purpose": purpose, "emotion": emotion, "characters": cast,
                       "environment": location, "framing": framing, "lighting_palette": light,
                       "image_prompt": prompt, "start_seconds": start, "end_seconds": end,
                       "duration_seconds": round(end-start, 2), "camera_movement": movement,
                       "timing_confidence": "lyric anchored" if 13.8 <= start < 189.27 and "Instrumental" not in section else "estimated within instrumental or transition"})
    storyboard = {"audio": "output/Small Revolutions.wav", "duration_seconds": duration,
                  "timing_source": "Measured PCM WAV duration; supplied LRC lyric starts; instrumental cuts and long outro estimated from structure",
                  "scenes": scenes}
    for name, data in (("visual-concept.json", concept), ("storyboard.json", storyboard)):
        (SONG / name).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    manifest = {"provider": None, "model": None, "parameters": {"aspect_intent": "16:9", "video_output_size": [1920, 1080]},
                "cost_usd": None, "status": "awaiting approved master and generation authorization",
                "source_audio": "output/Small Revolutions.wav", "scenes": {f"{n:02}": {"status": "planned"} for n in range(1,25)}}
    (SONG / "generation-manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    quality = {"status": "not_started", "generated_image_count": 0,
               "expected_image_count": 24, "contact_sheet_status": "pending image generation",
               "checks": {"lyric_alignment": "pending", "character_consistency": "pending", "environment_continuity": "pending", "anatomy": "pending", "composition": "pending", "clarity": "pending", "text_and_watermarks": "pending", "repetition": "pending", "video_compatibility": "pending"},
               "scenes": {f"{n:02}": {"status": "not_generated", "flagged_issues": []} for n in range(1,25)}}
    (SONG / "quality-report.json").write_text(json.dumps(quality, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
