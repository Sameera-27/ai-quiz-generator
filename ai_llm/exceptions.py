"""
Custom exceptions for the AI LLM pipeline.
"""


class AIQuizGeneratorError(Exception):
    """Base exception for all errors in AI LLM module."""
    pass


class DocumentLoadError(AIQuizGeneratorError):
    """Raised when loading a document fails (e.g. corrupt file, missing file)."""
    pass


class UnsupportedFileTypeError(AIQuizGeneratorError):
    """Raised when an unsupported file format is provided."""

    def __init__(self, extension: str, supported_types: list[str] = None):
        self.extension = extension
        self.supported_types = supported_types or [".pdf", ".docx", ".txt"]
        message = (
            f"Unsupported file type '{extension}'. "
            f"Supported file types are: {', '.join(self.supported_types)}"
        )
        super().__init__(message)


class TextProcessingError(AIQuizGeneratorError):
    """Raised when text cleaning or processing fails."""
    pass
