"""
Text cleaning module to normalize extracted document text.
"""

import re
import string


class TextCleaner:
    """
    Cleans raw text extracted from study materials while preserving essential meaning,
    formatting structures (bullet points, paragraphs), and mathematical/code notation.
    """

    def __init__(
        self,
        normalize_whitespace: bool = True,
        normalize_newlines: bool = True,
        strip_control_chars: bool = True,
        max_consecutive_newlines: int = 2,
    ):
        self.normalize_whitespace = normalize_whitespace
        self.normalize_newlines = normalize_newlines
        self.strip_control_chars = strip_control_chars
        self.max_consecutive_newlines = max_consecutive_newlines

    def clean(self, text: str) -> str:
        """
        Clean the input text string according to cleaner configuration.

        Args:
            text: Raw input text from loader.

        Returns:
            Cleaned and normalized text.
        """
        if not text:
            return ""

        cleaned = text

        # 1. Strip non-printable control characters (except \n, \r, \t)
        if self.strip_control_chars:
            # Control characters non-printable range excluding \t (9), \n (10), \r (13)
            cleaned = re.sub(r"[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]", "", cleaned)

        # 2. Trim trailing spaces on individual lines
        cleaned = re.sub(r"[ \t]+\n", "\n", cleaned)
        cleaned = re.sub(r"\n[ \t]+", "\n", cleaned)

        # 3. Normalize multiple spaces within lines (e.g. "hello   world" -> "hello world")
        if self.normalize_whitespace:
            cleaned = re.sub(r"[^\S\r\n]+", " ", cleaned)

        # 4. Normalize excessive consecutive newlines (e.g. \n\n\n\n -> \n\n)
        if self.normalize_newlines:
            pattern = r"\n{" + str(self.max_consecutive_newlines + 1) + r",}"
            replacement = "\n" * self.max_consecutive_newlines
            cleaned = re.sub(pattern, replacement, cleaned)

        # 5. Final strip of leading/trailing overall whitespace
        return cleaned.strip()
