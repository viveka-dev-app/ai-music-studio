import json
from pathlib import Path

song = Path('albums/repati-ki-chirunama/02-migilina-chillara')
concept = json.loads((song / 'visual-concept.json').read_text(encoding='utf-8'))
bounds = [0, 18.89, 23.25, 28.17, 32.53, 37.42, 42.14, 46.49,
          51.35, 55.5, 65.4, 74.52, 78.95, 83.99, 88.71, 92.97,
          97.97, 102.52, 107.03, 111.89, 120.70, 130.30, 137.59,
          148, 164.8]

# section, lyric anchor, purpose, emotion, people, place, framing, light, action, movement
rows = [
('Intro', 'instrumental bass hook', 'Establish the geography and the returning narrator', 'curious nostalgia', 'narrator', 'college_gate', 'wide street-level establishing shot', 'late afternoon dusty honey', 'The narrator walks toward the small tea stall left of the pale college gate; the blue chair is a tiny visual clue; ordinary students pass without posing.', 'slow lateral track'),
('Verse 1', 'కాలేజీ గేటు పక్కన / టీ కొట్టు అలాగే ఉంది', 'Recognize the stall as a durable landmark', 'affectionate recognition', 'narrator', 'tea_stall', 'medium over-shoulder view through kettle steam', 'soft warm side light', 'From behind the narrator, reveal the unchanged dented kettle and teal stall counter beside the college gate; his posture pauses in recognition.', 'gentle push through steam'),
('Verse 1', 'మన బెంచీ పోయి అక్కడ / ప్లాస్టిక్ కుర్చీ వచ్చింది', 'Show the missing shared place', 'small pang with dry humor', 'narrator', 'tea_stall', 'low close foreground chair, narrator soft in background', 'cream and dusty teal', 'One scuffed blue plastic chair occupies the exact footprint of an old bench; narrator notices it and gives the smallest rueful smile.', 'low sideways slide'),
('Verse 1', '“చక్కెర తక్కువ” అన్నా / టీ వాడు తల ఊపాడు', 'Make recognition mutual', 'comfortable familiarity', 'narrator,tea_vendor', 'tea_stall', 'medium two-shot across counter', 'warm stove glow, cool street fill', 'Narrator casually raises one finger while ordering less sugar; vendor nods before reaching for the steel kettle, a practiced exchange.', 'locked-off candid frame'),
('Verse 1', 'నువ్వు ఉంటే అడగకుండానే / రెండు టీలు చెప్పేవాడివి', 'Introduce the friend through a grounded memory', 'fondness', 'narrator,friend,tea_vendor', 'memory_stall', 'three-quarter medium memory shot', 'grainy honey memory', 'Three years earlier, the friend in rust checks cheerfully signals two teas before the narrator can speak; the old wooden bench and same counter establish the time layer.', 'brief pan from friend to narrator'),
('Chorus 1', 'మిగిలిన చిల్లర / జేబులో మోగింది', 'Introduce the coin motif', 'wistful playfulness', 'narrator', 'tea_stall', 'extreme close-up of hand and coins', 'amber glints against charcoal fabric', 'Narrator fingers a few ordinary metal coins inside his trouser pocket; the counter and kettle are defocused behind, no oversized or magical coins.', 'minute handheld drift'),
('Chorus 1', '“టీకి వస్తావా?” అని / నీకు రాయాలనిపించింది', 'Show impulse to reconnect without rendered phone text', 'hesitant hope', 'narrator', 'tea_stall', 'intimate side profile with phone in lower frame', 'muted blue and warm tea light', 'Narrator holds an unlocked phone with its screen angled away and glances toward the empty chair; he has not sent anything yet.', 'slow push'),
('Chorus 1', 'ఒక కప్పు నాకే / ఇంకొకటి నీకే', 'Create a visual space for the friend', 'tender absence', 'narrator', 'tea_stall', 'overhead still life, asymmetric composition', 'soft amber pool', 'One filled ceramic tea cup sits before the narrator; beside it an unoccupied clean saucer on the counter suggests a second place, no phantom person.', 'top-down drift'),
('Chorus 1', 'మాటలు తక్కువైనా / పర్లేదులే', 'Express ease rather than dramatic loss', 'acceptance', 'narrator', 'tea_stall', 'medium profile with generous negative space', 'gentle late afternoon', 'Narrator takes a quiet sip, looking at the street rather than into camera; the empty blue chair stays at the frame edge.', 'subtle pull back'),
('Instrumental', 'bass hook between chorus and verse', 'Let memories and present breathe', 'unforced nostalgia', 'narrator', 'tea_stall', 'wide view from across the road', 'cooling dusk', 'Roadside traffic passes between lens and the small stall; the narrator is a still figure at the counter, surrounded by ordinary motion.', 'slow tracking pass'),
('Verse 2', 'గొడవేమీ కాలేదు / దూరం మాత్రం పెరిగింది / మూడేళ్లు గడిచాయి', 'Suggest years of drift without inventing conflict', 'quiet regret', 'narrator,friend', 'memory_stall', 'wide two-plane composition', 'warm memory with restrained grain', 'Past and present suggested in one grounded view: two friends once sat on the old bench, now the narrator stands alone at the same counter; use a photographic double exposure only very subtly, no fantasy.', 'gentle dissolve in edit'),
('Verse 2', 'నీ పేరు ఫోన్లో ఉంది / పాత ఫొటో అలాగే ఉంది', 'Make the connection tangible', 'recognition', 'narrator,friend', 'tea_stall', 'close over-shoulder of phone and face', 'cool phone glow, warm background', 'Narrator looks at an old photo on his phone showing both friends at this stall; screen content is only a tiny recognizable photo, no readable interface or letters.', 'rack focus from phone to face'),
('Verse 2', '“ఎలా ఉన్నావ్?” అని రాశా / ఈసారి చెరపలేదు', 'Show the decision to keep the message', 'resolve', 'narrator', 'tea_stall', 'tight hands-and-face diagonal', 'last warm strip of daylight', 'His thumb stops above a phone screen turned away from lens; his expression settles from doubt into calm; no visible words.', 'small push'),
('Chorus 2', 'మిగిలిన చిల్లర / జేబులో మోగింది', 'Repeat the motif with new purpose', 'anticipation', 'narrator', 'tea_stall', 'low macro on coins at pocket seam', 'copper highlights, dusk blue', 'A few coins press against his palm as his other hand steadies the phone; same charcoal trousers and wristwatch.', 'tiny arc'),
('Chorus 2', '“టీకి వస్తావా?” అని / నీకు రాయాలనిపించింది', 'Sustain the unsent invitation', 'tentative courage', 'narrator', 'tea_stall', 'medium view from inside stall', 'vendor stove glow against blue dusk', 'Vendor works in the near foreground while narrator studies the phone at the counter beyond; the empty chair remains visible.', 'foreground reveal'),
('Chorus 2', 'ఒక కప్పు నాకే / ఇంకొకటి నీకే', 'Turn imagined companionship into a concrete gesture', 'hope', 'narrator,tea_vendor', 'tea_stall', 'close three-quarter view of kettle and cups', 'rich amber tea reflections', 'Vendor pours one tea while a second clean cup waits at the edge of frame; narrator watches, not yet ordering the second.', 'slow tilt with pour'),
('Chorus 2', 'మాటలు తక్కువైనా / పర్లేదులే', 'Prepare for an easy conversation', 'softening', 'narrator', 'tea_stall', 'intimate frontal close-up, eyes off-camera', 'balanced tungsten and dusk blue', 'Narrator exhales into a barely visible smile, comfortable with the idea that the reunion may be quiet.', 'gentle pull back'),
('Bridge', 'సెండ్ నొక్కా / ఫోన్ పక్కన పెట్టా', 'Mark the irreversible small action', 'nervous relief', 'narrator', 'tea_stall', 'close side view of hand placing phone by cup', 'warm counter light', 'His thumb has just pressed send, shown through the decisive hand motion; he places phone face down beside the tea, with no legible screen.', 'short downward tilt'),
('Bridge', 'టీ చల్లారేలోపు', 'Let the wait feel real and brief', 'suspended attention', 'narrator', 'tea_stall', 'macro of steam thinning over tea', 'dim amber and soft indigo', 'Steam curls above a cooling cup while his hands stay still beyond it; phone lies face down, no notification graphics.', 'locked macro'),
('Bridge / Final chorus', 'నీ జవాబు వచ్చింది / మిగిలిన చిల్లర', 'Show the reply landing as a physical beat', 'surprised relief', 'narrator', 'tea_stall', 'medium reaction seen through stall opening', 'a small warm highlight on face', 'A soft phone vibration makes narrator turn; he lifts it and smiles with contained surprise, screen invisible to camera.', 'quick restrained push'),
('Final chorus', 'ఇంకా జేబులోనే', 'Show that change remained while the decision changed', 'release', 'narrator', 'tea_stall', 'close detail of hand leaving coins in pocket', 'dusk blue with amber edge', 'He lets the coins fall back into his pocket instead of spending them; the other hand lightly holds the phone.', 'short downward slide'),
('Final chorus', '“ఆదివారం కలుద్దాం” / అని నువ్వు రాశావే', 'Make Sunday tangible without rendering text', 'clear joy', 'narrator', 'tea_stall', 'wide medium shot with gate in background', 'last amber of evening', 'Narrator reads an unseen message, glances toward the blue chair, and allows a genuine understated grin; the vendor continues working nearby.', 'slow widening move'),
('Final chorus / Outro', 'ఒక కప్పు నాకే / ఇంకొకటి నీకే / ఇద్దరం కలిసే', 'Visualize the promised later meeting', 'warm recognition', 'narrator,friend', 'sunday_stall', 'wide two-shot from across counter', 'distinct bright Sunday morning', 'At the same stall on a later quiet morning, both friends arrive in frame and exchange an easy familiar greeting; old bench remains gone and blue chair stays.', 'gentle lateral track'),
('Outro', 'instrumental bass hook after ఇద్దరం కలిసే', 'Close on shared tea and modest continuity', 'companionable ease', 'narrator,friend', 'sunday_stall', 'intimate hands-and-cups close-up with faces soft behind', 'warm clear morning', 'Two filled tea cups sit side by side on the same teal counter; friends converse casually out of focus behind them, coins still visible in narrator pocket seam, no theatrical embrace.', 'slow pull back'),
]

assert len(rows) == len(bounds) - 1 == 24
identity = {
    'narrator': 'Same narrator: ' + concept['characters']['narrator']['identity'] + '; ' + concept['characters']['narrator']['wardrobe'],
    'friend': 'Same friend: ' + concept['characters']['friend']['identity'] + '; ' + concept['characters']['friend']['wardrobe'],
    'tea_vendor': 'Same tea vendor: ' + concept['characters']['tea_vendor']['identity'] + '; ' + concept['characters']['tea_vendor']['wardrobe'],
}
scenes = []
for i, row in enumerate(rows, 1):
    section, anchor, purpose, emotion, people, place, framing, light, action, movement = row
    people = people.split(',')
    prompt = (f"Photorealistic poetic-realist cinematic still for a Telugu indie-groove music video. "
              f"{action} Location continuity: {concept['environments'][place]} "
              f"{'; '.join(identity[p] for p in people)}. "
              f"Framing: {framing}. Lighting and palette: {light}. "
              "Candid natural anatomy and understated emotion; landscape 16:9 composition for 1920x1080 video; "
              "no visible text, captions, readable phone words, logos or watermarks; no romance or melodrama.")
    scenes.append({'number': i, 'section': section, 'lyric_anchor': anchor,
                   'narrative_purpose': purpose, 'emotion': emotion,
                   'characters': people, 'environment': place, 'framing': framing,
                   'lighting_palette': light, 'image_prompt': prompt,
                   'start_seconds': bounds[i-1], 'end_seconds': bounds[i],
                   'duration_seconds': round(bounds[i]-bounds[i-1], 2),
                   'camera_movement': movement})

board = {'audio': 'output/మిగిలిన చిల్లర.wav', 'duration_seconds': 164.8,
         'timing_source': 'measured WAV duration and LRC lyric starts; cuts within sections and instrumental passages are editorial estimates',
         'scenes': scenes}
(song / 'storyboard.json').write_text(json.dumps(board, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
