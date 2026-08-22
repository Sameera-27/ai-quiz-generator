"""
Unit tests for TextCleaner.
"""

from ai_llm.cleaner import TextCleaner


def test_normalize_whitespace():
    cleaner = TextCleaner(normalize_whitespace=True)
    raw = "Artificial   Intelligence    and   Machine  Learning."
    cleaned = cleaner.clean(raw)
    assert cleaned == "Artificial Intelligence and Machine Learning."


def test_normalize_newlines():
    cleaner = TextCleaner(normalize_newlines=True, max_consecutive_newlines=2)
    raw = "Header\n\n\n\n\nSection 1 text.\n\n\nSection 2 text."
    cleaned = cleaner.clean(raw)
    assert cleaned == "Header\n\nSection 1 text.\n\nSection 2 text."


def test_strip_control_chars():
    cleaner = TextCleaner(strip_control_chars=True, normalize_whitespace=True)
    raw = "Valid text\x00 with null byte\x07 and tab\t intact.\nLine 2"
    cleaned = cleaner.clean(raw)
    assert "\x00" not in cleaned
    assert "\x07" not in cleaned
    assert "Valid text with null byte and tab intact.\nLine 2" in cleaned or "Valid text with null byte and tab\t intact.\nLine 2" in cleaned


def test_preserve_meaning_and_bullets():
    cleaner = TextCleaner()
    raw = """
    * Item 1: E = mc^2 equation
    * Item 2: F = m * a
    """
    cleaned = cleaner.clean(raw)
    assert "* Item 1: E = mc^2 equation" in cleaned
    assert "* Item 2: F = m * a" in cleaned
