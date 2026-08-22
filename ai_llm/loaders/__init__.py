"""
Document loaders subpackage.
"""

from ai_llm.loaders.base import BaseDocumentLoader
from ai_llm.loaders.pdf_loader import PDFLoader
from ai_llm.loaders.docx_loader import DOCXLoader
from ai_llm.loaders.txt_loader import TXTLoader
from ai_llm.loaders.factory import DocumentLoaderFactory

__all__ = [
    "BaseDocumentLoader",
    "PDFLoader",
    "DOCXLoader",
    "TXTLoader",
    "DocumentLoaderFactory",
]
