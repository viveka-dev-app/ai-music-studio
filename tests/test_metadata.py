from ai_music_studio.metadata import safe_slug


def test_safe_slug_ascii_and_fallback():
    assert safe_slug("Hello World!") == "hello-world"
    assert safe_slug("తొలి వాన", "song") == "song"

