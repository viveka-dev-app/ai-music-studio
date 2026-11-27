import gzip
import json

import numpy as np
import pytest

from audio_visualizer import VisualizerConfig, VisualizerEngine, PATTERNS
from audio_visualizer.smoothing import AttackRelease


@pytest.fixture
def features(tmp_path):
    count=120
    doc={"schema_version":"1.0.0","metadata":{"duration_seconds":2.0,"feature_fps":60,
         "frame_count":count,"spectrum_bands":8,"full_spectrum_included":False},
         "features":{key:[0.3]*count for key in ("rms","bass_energy","onset_strength","spectral_flux","beat_pulse")},
         "events":{"beats":[.5,1.0,1.5],"onsets":[.25,.75,1.25],"bpm":120}}
    doc["features"]["rms"]=list(np.linspace(0,1,count))
    doc["features"]["spectrum"]=[[i/8 for i in range(8)] for _ in range(count)]
    path=tmp_path/"features.json.gz"
    with gzip.open(path,"wt",encoding="utf-8") as stream:
        json.dump(doc,stream)
    return path


def test_all_patterns_are_rgba_and_deterministic(features):
    engine=VisualizerEngine(VisualizerConfig(width=320,height=180,mode="fixed"))
    engine.load_features(features)
    for pattern in PATTERNS:
        engine.config.pattern=pattern
        engine.segments=engine.build_timeline()
        frame=engine.frame(.75)
        assert frame.size==(320,180)
        assert frame.mode=="RGBA"
        assert frame.tobytes()==engine.frame(.75).tobytes()


def test_interpolation_and_events(features):
    engine=VisualizerEngine(VisualizerConfig(width=320,height=180))
    engine.load_features(features)
    tl=engine.timeline
    assert 0 < tl.at(.5)["rms"] < 1
    assert tl.events_between(.5,1.0)["beats"]==[.5]
    assert tl.events_between(.5,1.0)["onsets"]==[.75]
    assert engine.segments[0]["start"]==0
    assert engine.segments[-1]["end"]==2


def test_smoothing_uses_elapsed_time():
    a=AttackRelease()
    single=a.update(1,.1)
    b=AttackRelease()
    b.update(1,.05)
    assert b.update(1,.05)==pytest.approx(single)
