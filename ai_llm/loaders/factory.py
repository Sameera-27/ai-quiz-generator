"""
Document Loader Factory and file type dispatcher.
"""

import os
from typing import Dict, Type, Optional
from ai_llm.loaders.base import BaseDocumentLoader
from ai_llm.loaders.pdf_loader import PDFLoader
from ai_llm.loaders.docx_loader import DOCXLoader
from ai_llm.loaders.txt_loader import TXTLoader
from ai_llm.models import LoadedDocument
from ai_llm.exceptions import UnsupportedFileTypeError


class DocumentLoaderFactory:
    """
    Factory class that returns appropriate document loader based on file extension.
    """

    _LOADER_REGISTRY: Dict[str, Type[BaseDocumentLoader]] = {
        ".pdf": PDFLoader,
        ".docx": DOCXLoader,
        ".txt": TXTLoader,
    }

    @classmethod
    def get_loader(cls, file_path: str) -> BaseDocumentLoader:
        """
        Returns loader instance based on file extension.

        Args:
            file_path: Target document path.

        Returns:
            An instance of BaseDocumentLoader.

        Raises:
            UnsupportedFileTypeError: If file extension is not supported.
        """
        ext = os.path.splitext(file_path)[1].lower()
        if not ext or ext not in cls._LOADER_REGISTRY:
            supported = list(cls._LOADER_REGISTRY.keys())
            raise UnsupportedFileTypeError(extension=ext or "no extension", supported_types=supported)

        loader_cls = cls._LOADER_REGISTRY[ext]
        return loader_cls()

    @classmethod
    def load(cls, file_path: str, document_id: Optional[str] = None) -> LoadedDocument:
        """
        Convenience method to load document directly via factory.
        """
        loader = cls.get_loader(file_path)
        return loader.load(file_path=file_path, document_id=document_id)
