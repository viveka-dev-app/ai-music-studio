"""Create the lyric-timed visual plan for Half of the Speech."""
from __future__ import annotations

import json
import wave
from pathlib import Path

from ai_music_studio.media import existing_media

ROOT = Path(__file__).resolve().parents[1]
SONG = ROOT / "albums/small-revolutions/06-half-of-the-speech"
AUDIO = existing_media(SONG / "output/Half of the Speech.wav")
with wave.open(str(AUDIO), "rb") as wav:
    duration = wav.getnframes() / wav.getframerate()

daughter = ("The adult daughter and first-person narrator, about 35, medium-brown skin, oval face, "
            "dark almond eyes, small mole by her right cheek, dark shoulder-length wavy hair with a side part; "
            "muted teal blouse, charcoal trousers, small plain gold earrings, canvas shoulder bag. "
            "As a nine-year-old memory only: same eyes and mole, dark bob haircut, faded yellow cardigan.")
father = ("Her father, about 68, medium-brown skin, lean build, kind deep-set dark eyes, salt-and-pepper "
          "short hair and neat moustache; pale blue checked shirt with sleeves usually rolled, dark brown trousers, "
          "simple brown leather belt. The gifted silver watch appears on his left wrist during the gathering; "
          "he later takes it off to clear cups.")
style = ("Intimate observational chamber-pop film still, natural faces and hands, subtle film grain, "
         "lived-in textures, restrained emotion, 16:9 horizontal composition for a 1920x1080 music video. "
         "No readable writing, numbers, captions, logos, subtitles, collage, or watermark.")

concept = {
    "title": "Half of the Speech", "language": "English", "audio": "output/Half of the Speech.wav",
    "duration_seconds": round(duration, 3),
    "theme": "A daughter finds that a few plain words at her father's retirement gathering carry more love than a polished speech.",
    "interpretation": {
        "story": "At a modest retirement gathering, a daughter begins a prepared tribute. Her father smiles as he did when she was a child, and she abandons the rehearsed jokes. Her spoken memory of his tired but attentive homecomings opens into quiet memories of his workday routines. Later she imagines Sunday tea and the old album. He accepts the unfinished speech and helps clear the cups. The remaining words become a promise of ordinary future time together.",
        "narrator": "An adult daughter addresses her father directly. The woman who sings is represented by the daughter; the song does not establish a spouse or other central relatives.",
        "central_emotion": "Tender gratitude under embarrassment, becoming relief and unhurried closeness.",
        "relationships": "Father and daughter, with unnamed colleagues and family as unobtrusive gathering guests.",
        "indirect_emotions": "The too-high microphone and folded paper reveal self-consciousness; an absent lunch tin and unused bus stop suggest retirement's uncertainty; the cup and watch express his habitual care.",
        "cultural_context": "An ordinary, unspecified contemporary family setting. The lyrics do not establish ethnicity or region; use consistent, unbranded local detail without assigning a ceremonial tradition.",
        "musical_journey": "Felt-piano introduction; conversational verses; exposed pre-chorus; open, unhurried choruses; memory-led second verse; strings in the bridge; a quieter final chorus; piano-and-cello coda."
    },
    "central_narrative": "One gathering, remembered mornings, and the Sunday afternoon still to come; a speech becomes an ongoing conversation.",
    "visual_style": "Poetic realism in a modest family drama, shot like a restrained 35mm independent film rather than a glossy retirement advertisement.",
    "art_direction": "Tactile paper, ceramic cups, scuffed wooden furniture, simple clothing, and the silver watch. Keep the gathering and home physically credible and connected through the same people and objects.",
    "palette_and_lighting": "Gathering: soft late-afternoon window light, muted teal, warm cream, walnut, and silver. Work memories: pre-dawn blue with practical kitchen amber. Sunday: clean, quiet daylight. Coda: warm light without a sunset cliché.",
    "motifs": ["half-folded speech", "silver watch", "ceramic cups", "untouched or missing lunch tin", "ordinary bus stop", "father's attentive smile", "time as shared domestic space"],
    "characters": {
        "daughter": {"description": daughter, "continuity": "Same face and adult outfit throughout present day; canvas bag carries folded speech. Child version appears only as a brief memory."},
        "father": {"description": father, "continuity": "Same face and checked shirt at gathering and Sunday; work-memory version has same features, a darker work jacket, and no retirement watch."},
        "guests": {"description": "A few ordinary adult colleagues and relatives in subdued everyday clothes, softly present, no recurring individual identity or invented subplot."}
    },
    "environments": {
        "hall": "A small community-room retirement gathering: cream walls, tall left-hand windows, walnut rectangular table, plain upholstered chairs, modest cups and teapot, short microphone stand on the table, no banners or legible cards.",
        "home": "The father's familiar compact house: pale sage kitchen, white ceramic sink, narrow wooden table, blue enamel lunch tin kept by the back door, kettle, worn photo album, simple curtains.",
        "bus stop": "A quiet residential bus stop outside the same neighborhood at pre-dawn, worn bench, low brick wall, tree shadow, no readable signage or adverts.",
        "Sunday": "The same compact home in afternoon daylight, with the narrow table, strong tea in mismatched ceramic cups and the old photo album."
    },
    "beginning": "A watch is presented and the daughter gathers herself to speak.",
    "development": "Her carefully drafted words give way to one specific memory of being seen after a long workday.",
    "climax": "Her father gently stops the speech, removes the watch and clears cups.",
    "resolution": "The other half of the speech travels home in her bag; Sunday offers time to say it slowly.",
    "continuity_method": "Repeat character and location descriptions in each prompt. Use a reviewed generated reference when supported; without reference conditioning, exact identity matching cannot be guaranteed."
}

# Starts use LRC anchors where possible; intervening cuts and instrumental holds are editorial estimates.
rows = [
 (0,13.60,"Intro","felt piano","Introduce the unfinished tribute","anticipation",[],"hall","wide from empty doorway","soft late-afternoon gold","The quiet hall before guests settle: one too-high tabletop microphone, a small wrapped box and a folded sheet on the walnut table; empty chairs make space for the coming speech.","slow doorway push"),
 (13.60,22.14,"Verse 1","silver watch / checked if it was working","Reveal the father's modest reaction","bashful warmth",["father"],"hall","intimate hands and face medium","warm window side light","The father checks the new silver watch on his left wrist, then looks back at the little presentation box, uncertain where to put it; no showy celebration.","gentle lateral slide"),
 (22.14,29.53,"Verse 1","little box / three jokes on paper","Join two forms of awkward affection","affectionate nerves",["daughter","father"],"hall","over-shoulder tabletop detail","cream and walnut","From behind the daughter's shoulder, the father holds the little box while her folded speech lies in foreground with all marks illegible; the two share the table without posing.","slow rack focus"),
 (29.53,39.36,"Verse 1","everybody faced the table / microphone too high","Put her in the room's gentle pressure","self-consciousness",["daughter","father","guests"],"hall","low wide from far end of table","muted daylight","A few guests face the walnut table. The daughter stands beside the microphone, visibly too high for comfortable speaking, while her father sits nearby attentive, not expectant.","slow side dolly"),
 (39.36,47.80,"Pre-chorus","first few lines / years and miles / smiled","Turn the formal occasion into a private exchange","recognition",["daughter","father"],"hall","daughter foreground, father in focus","soft face-level window light","The daughter lowers her prepared sheet mid-sentence; beyond her shoulder her father offers a small familiar smile across the crowded room. Guests recede into soft focus.","subtle push toward father"),
 (47.80,53.59,"Pre-chorus","like you did when I was nine","Make the smile a lived memory","safe remembrance",["daughter","father"],"home","child-height doorway memory","warm early morning lamp","Brief remembered morning: the father in dark work jacket bends to listen to his nine-year-old daughter in faded yellow cardigan at the familiar kitchen doorway; same restrained smile, never sentimental posing.","gentle child-height drift"),
 (53.59,65.93,"Chorus 1","I only said half / room was full / you heard me","Show one listener within many","vulnerability heard",["daughter","father","guests"],"hall","wide with long negative space","hushed gold and teal","The daughter speaks plainly at the too-high microphone, speech sheet lowered at her side. Her father leans forward to listen; the room is full but the framing links only their eyes.","slow inward push"),
 (65.93,75.10,"Chorus 1","came home tired / asked about my day / Sunday afternoon","Give her chosen memory weight","gratitude",["daughter","father"],"home","medium kitchen threshold memory","pre-dawn blue turning to home amber","Memory of the father coming home tired in dark work jacket, lunch tin in hand, pausing to listen to his young daughter's animated account at the narrow table; both natural and unposed.","gentle doorway track"),
 (75.10,83.53,"Instrumental","after first chorus","Let unsaid words breathe","quiet release",["daughter"],"hall","overhead close-up of hands","warm table pool","The daughter's hand folds the unspoken second half of the plain speech beneath the first half; no legible words, silver watch and ceramic cups softly present across the table.","small overhead drift"),
 (83.53,96.00,"Verse 2","never liked a big fuss / washed your cup before work","Observe the father's daily care","respect",["father"],"home","side profile at kitchen sink","predawn cobalt and practical amber","Earlier workday: father in dark jacket carefully washes his own ceramic cup at the white sink before sunrise, blue enamel lunch tin waiting by the door. No dramatic hardship cues.","restrained side dolly"),
 (96.00,105.93,"Verse 2","no early bus / no lunch tin by door / all this time","Show changed routine without a void cliché","uncertain freedom",["father"],"home","wide from back door","cool morning natural light","Present-day kitchen: the father in pale blue checked shirt stands by the back door, the familiar lunch tin now on a shelf rather than ready to go; he notices the open morning and rests a hand on the doorframe.","slow pull back"),
 (105.93,115.10,"Chorus 2","I only said half / room was full","Return to the shared moment with a new angle","steadier tenderness",["daughter","father","guests"],"hall","profile two-shot across table","soft cream daylight","In profile across the walnut table, daughter and father exchange a brief look while the other guests continue to listen quietly. The microphone is now peripheral, the folded sheet in her hand.","slow arc"),
 (115.10,123.53,"Chorus 2","came home tired / still asked about my day","See the gesture from the child's perspective","being seen",["daughter","father"],"home","child-eye close medium memory","single amber kitchen lamp","Nine-year-old daughter's eye-level view of her father sitting down despite fatigue, lunch tin set aside, giving her full attention across the familiar narrow table. Keep faces subtle and hands believable.","small push toward father"),
 (123.53,135.71,"Chorus 2 to instrumental","other half / Sunday afternoon","Turn deferred words into anticipation","hopeful quiet",["daughter"],"home","still-life with partial human presence","calm afternoon preview","At the familiar table, an old photo album is closed beside a kettle and two mismatched cups; adult daughter's teal sleeve enters frame to touch the album. This is a preview of Sunday, not a new occasion.","slow tabletop slide"),
 (135.71,146.15,"Instrumental lead-in","toward bridge strings","Create a breath before imagined conversation","openness",["daughter","father"],"Sunday","wide through kitchen doorway","clear Sunday daylight","At the same compact house on a quiet Sunday, the daughter sets her canvas bag down while her father fills the kettle. Both occupy separate parts of one modest, sunlit room; no embrace staged for camera.","gentle doorway push"),
 (146.15,153.00,"Bridge","old photo album / tea too strong","Make the future ordinary and specific","affection",["daughter","father"],"Sunday","overhead table medium","soft window white and warm wood","The old photo album opens between them; father pours tea that looks unusually dark into mismatched ceramic cups while daughter steadies the album. Photograph details are indistinct and contain no readable text.","slow overhead descend"),
 (153.00,160.72,"Bridge","mornings when the house was never calm","Remember family life without inventing people","fond amusement",["daughter","father"],"Sunday","medium two-shot from sink","bright gentle daylight","Father and daughter lean over an old album together, sharing a small laugh over a blurred family snapshot; the used cups and kettle sit in the familiar kitchen, with no new identifiable relatives depicted.","subtle side move"),
 (160.72,166.33,"Final chorus","I only said half / that's enough","Let acceptance replace performance","relief",["daughter","father"],"hall","intimate face-level two-shot","soft late-day warmth","Back at the retirement gathering, the daughter lowers her speech completely; her father gives a tiny accepting nod, as though 'that's enough.' Close and natural, no tears or applause.","slow push in"),
 (166.33,172.32,"Final chorus","took off your new watch / clear the cups","Find the song's true emotional climax","humble love",["father"],"hall","extreme close detail hands","silver glint in warm ambient light","The father carefully removes the new silver watch from his left wrist and sets it beside the little box before reaching for used ceramic cups. Believable hand anatomy; no extra hands.","tiny lateral track"),
 (172.32,178.93,"Final chorus","clear the cups / folded other half","Show his nature continuing into retirement","tender recognition",["daughter","father"],"hall","wide from table end","warm room light deepening","The father in rolled-sleeve checked shirt quietly stacks cups at the end of the gathering while daughter watches with a private smile and folds her speech. A few guests chat softly in background.","slow pull back"),
 (178.93,186.50,"Final chorus","put it in my bag / tell you slowly","Carry the unsaid words forward","unhurried promise",["daughter"],"hall","bag and hand close-up","warm cream with teal accent","The daughter slips the half-folded, illegible speech into her worn canvas shoulder bag; father and emptying hall only soft shapes beyond. The gesture is gentle, not final.","slow rack focus"),
 (186.50,200.00,"Outro","piano and cello opening","Leave the social room behind","settling",["daughter","father"],"hall","architectural wide from doorway","last soft window light","After the gathering, daughter and father carry a few cups together past the same walnut table and empty chairs; the microphone stands unused, silver watch still beside its box.","slow backward dolly"),
 (200.00,215.00,"Outro","instrumental continuation","Give future conversation a place","ease",["daughter","father"],"Sunday","wide from kitchen window","natural Sunday afternoon","On Sunday they sit at the narrow kitchen table with the album, strong tea and open window; their conversation is evident in attentive posture, not performative smiles. Same clothing and house.","unhurried lateral slide"),
 (215.00,duration,"Outro","piano and cello tail","End with time shared rather than a completed speech","peace",["daughter","father"],"Sunday","quiet rear wide","gentle diffuse afternoon","From behind, father and daughter remain at the modest kitchen table, two cups and open album between them. Her canvas bag with the folded speech rests by the chair, unused; empty space and soft daylight allow the final note to linger.","locked hold with barely perceptible push"),
]

assert len(rows) == 24
scenes = []
for number, (start, end, section, anchor, purpose, emotion, characters, env, framing, light, action, movement) in enumerate(rows, 1):
    identity = " ".join(x for name, x in (("daughter", daughter), ("father", father)) if name in characters)
    prompt = (f"{action} Location continuity: {concept['environments'][env]} "
              f"Character continuity: {identity} Camera: {framing}. Lighting and palette: {light}. {style}")
    scenes.append({"number": number, "section": section, "lyric_anchor": anchor,
                   "narrative_purpose": purpose, "emotion": emotion, "characters": characters,
                   "environment": env, "framing": framing, "lighting_palette": light,
                   "image_prompt": prompt, "camera_movement": movement,
                   "start_seconds": round(start, 3), "end_seconds": round(end, 3),
                   "duration_seconds": round(end-start, 3),
                   "timing_note": "LRC anchor" if start in {0,13.60,22.14,29.53,39.36,47.80,53.59,83.53,105.93,123.53,146.15,160.72,166.33} else "director estimate between LRC anchors"})

def write(name: str, value: dict) -> None:
    (SONG / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

write("visual-concept.json", concept)
write("storyboard.json", {"audio": "output/Half of the Speech.wav", "duration_seconds": round(duration, 3),
                           "timing_source": "Measured PCM WAV duration; LRC vocal anchors; other cuts are directorial estimates, not beat-detected",
                           "scenes": scenes})
print(f"Planned {len(scenes)} contiguous scenes over {duration:.3f} seconds")
