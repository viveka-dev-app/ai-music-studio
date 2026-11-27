from pathlib import Path
import os
import shutil
from gradio_client import Client

SERVER = 'https://1g0niglz3q8nc9-8001.proxy.runpod.net/'
OUTPUT = Path(__file__).resolve().parent / 'telugu_test_song.mp3'

LYRICS = '''[Verse 1]
తొలి వాన చినుకుల్లో
నీ జ్ఞాపకం తడిసిందే
మౌనంగా నా గుండెలో
నీ పేరే వినిపించిందే

[Chorus]
ఓ ప్రియా నా ప్రియా
నువ్వే నా ఊపిరియా
ఈ వాన పాటలో
నువ్వే నా రాగమా

[Verse 2]
చల్లగాలి తాకిన వేళ
నీ నవ్వే గుర్తొచ్చిందే
నీతోనే నా ప్రయాణం
ఎప్పటికీ సాగాలే

[Chorus]
ఓ ప్రియా నా ప్రియా
నువ్వే నా ఊపిరియా
ఈ వాన పాటలో
నువ్వే నా రాగమా

[Outro]
తొలి వాన చినుకుల్లో
మన ప్రేమ నిలిచిందే'''

STYLE = ('Telugu cinematic romantic ballad, warm expressive male vocals, '
         'gentle acoustic guitar, soft piano, lush strings, Indian flute, '
         'rainy evening mood, memorable melodic chorus, 76 BPM, polished production')

# Values follow the exact /generation_wrapper signature from the test-api log.
# Indices 20 and 48 are intentionally absent in that endpoint.
P = {
    0: STYLE, 1: LYRICS, 2: 76, 3: '', 4: '4', 5: 'te',
    6: 8, 7: 7.0, 8: True, 9: '-1', 10: None,
    11: 240, 12: 1, 13: None, 14: '', 15: 0.0, 16: -1,
    17: 'Fill the audio semantic mask based on the given conditions:',
    18: 1.0, 19: 0.0, 21: False, 22: False, 23: 0.0,
    24: 1.0, 25: 3.0, 26: 'ode', 27: 'euler', 28: 0.0,
    29: 0.0, 30: True, 31: 'double', 32: 0.02, 33: 0.06,
    34: 'haar', 35: '', 36: 'mp3', 37: '192k', 38: 48000,
    39: 0.85, 40: True, 41: 2.0, 42: 0, 43: 0.9,
    44: 'NO USER INPUT', 45: True, 46: False, 47: True,
    49: False, 50: True, 51: False, 52: False, 53: 0.5,
    54: 8, 55: 'vocals', 56: [], 57: True, 58: -1.0,
    59: 0.0, 60: 0.0, 61: 0.0, 62: 1.0,
    63: 'balanced', 64: 0.5, 65: 0.0, 66: '',
    67: False, 68: '', 69: '', 70: 0.0, 71: 1.0,
    72: 1, 73: False,
}

def find_audio_files(value):
    """Walk nested Gradio response structures and find downloaded MP3 files."""
    if isinstance(value, (str, Path)):
        candidate = Path(str(value))
        if candidate.is_file() and candidate.suffix.lower() == '.mp3':
            yield candidate
    elif isinstance(value, dict):
        for item in value.values():
            yield from find_audio_files(item)
    elif isinstance(value, (list, tuple)):
        for item in value:
            yield from find_audio_files(item)


if __name__ == '__main__':
    import pprint
    print('Connecting to ACE-Step...')
    password = os.getenv("ACE_STEP_PASSWORD")
    if not password:
        raise RuntimeError("Set ACE_STEP_PASSWORD; credentials are no longer embedded in source")
    client = Client(SERVER, auth=(os.getenv("ACE_STEP_USERNAME", "studio"), password))
    print('Generating Telugu test song...')
    args = [P[i] for i in range(74) if i not in (20, 48)]
    try:
        result = client.predict(*args, api_name='/generation_wrapper')
        diagnostic = Path(__file__).resolve().parent / 'generation_response.txt'
        diagnostic.write_text(pprint.pformat(result, width=110), encoding='utf-8')
        print(f'Full API response saved to: {diagnostic}')
        if isinstance(result, (list, tuple)) and len(result) > 10:
            print('Generation status:', result[10])
            print('Generation details:', result[9])
        print('Response structure:')
        if isinstance(result, (list, tuple)):
            for index, item in enumerate(result):
                preview = repr(item)
                print(f'  [{index}] {type(item).__name__}: {preview[:300]}')
        else:
            print(type(result).__name__, repr(result)[:1000])

        files = list(find_audio_files(result))
        if files:
            shutil.copyfile(files[0], OUTPUT)
            print(f'Saved MP3: {OUTPUT}')
        else:
            print('No locally downloaded MP3 path found in the response.')
            print('Please share generation_response.txt (remove any private data first).')
            print('The audio may be referenced by a URL or returned in a Gradio gallery structure.')
    except Exception as exc:
        print(f'Generation failed: {type(exc).__name__}: {exc}')
        raise
