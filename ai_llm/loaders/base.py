"""
Base abstract document loader interface.
"""

from abc import ABC, abstractmethod
import os
import uuid
from typing import Optional
from ai_llm.models import LoadedDocument
from ai_llm.exceptions import DocumentLoadError, UnsupportedFileTypeError


class BaseDocumentLoader(ABC):
    """
    Abstract base class for all file type loaders.
    """

    @abstractmethod
    def load(self, file_path: str, document_id: Optional[str] = None) -> LoadedDocument:
        """
        Extract text and page/section structure from target file.

        Args:
            file_path: Path to the target document.
            document_id: Optional custom document ID. Generated if not provided.

        Returns:
            LoadedDocument object containing pages and metadata.
        """
        pass

    def _validate_file_exists(self, file_path: str) -> None:
        """Helper to ensure file path exists before loading."""
        if not os.path.exists(file_path):
            raise DocumentLoadError(f"File not found: '{file_path}'")
        if not os.path.isfile(file_path):
            raise DocumentLoadError(f"Path is not a valid file: '{file_path}'")

    def _generate_document_id(self, file_path: str, document_id: Optional[str] = None) -> str:
        """Returns document_id or generates a clean UUID-based ID."""
        if document_id:
            return document_id
        base_name = os.path.splitext(os.path.basename(file_path))[0]
        sanitized = "".join(c if c.isalnum() else "_" for c in base_name)
        unique_suffix = uuid.uuid4().hex[:8]
        return f"{sanitized}_{unique_suffix}"
