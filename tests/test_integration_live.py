"""Opt-in live smoke test. Set RUN_ACE_STEP_INTEGRATION=1; this consumes GPU time."""

import os

import pytest

from ai_music_studio.client import AceStepClient
from ai_music_studio.config import Settings


@pytest.mark.integration
@pytest.mark.skipif(os.getenv("RUN_ACE_STEP_INTEGRATION") != "1", reason="live test is opt-in")
def test_live_rest_api_exposes_models():
    schema = AceStepClient(Settings.from_env()).inspect_api()
    assert "models" in schema
