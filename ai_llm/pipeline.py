"""
High-level DocumentProcessor pipeline combining document loading, cleaning, and chunking.
"""

from typing import List, Optional, Tuple, Sequence
from ai_llm.loaders.factory import DocumentLoaderFactory
from ai_llm.cleaner import TextCleaner
from ai_llm.chunker import DocumentChunker
from ai_llm.models import LoadedDocument, DocumentChunk, DocumentPage


class DocumentProcessor:
    """
    Main entry point for Phase 1 document processing pipeline.
    Orchestrates: File Loading -> Text Cleaning -> Page-aware Chunking.
    """

    def __init__(
        self,
        chunk_size: int = DocumentChunker.DEFAULT_CHUNK_SIZE,
        chunk_overlap: int = DocumentChunker.DEFAULT_CHUNK_OVERLAP,
        separators: Optional[Sequence[str]] = None,
        clean_text: bool = True,
        cleaner: Optional[TextCleaner] = None,
    ):
        """
        Initialize the DocumentProcessor with configurable options.

        Args:
            chunk_size: Max characters per chunk.
            chunk_overlap: Overlapping characters between consecutive chunks.
            separators: Optional list of split separators for chunker.
            clean_text: Whether to apply text cleaning during processing.
            cleaner: Optional custom TextCleaner instance.
        """
        self.clean_text = clean_text
        self.cleaner = cleaner if cleaner else TextCleaner()
        self.chunker = DocumentChunker(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            separators=separators,
        )

    def process_file(
        self, file_path: str, document_id: Optional[str] = None
    ) -> Tuple[LoadedDocument, List[DocumentChunk]]:
        """
        Process a document file end-to-end: load, clean, and chunk.

        Args:
            file_path: Path to PDF, DOCX, or TXT document.
            document_id: Optional custom document ID.

        Returns:
            Tuple of (LoadedDocument, List[DocumentChunk])
        """
        # 1. Load document via factory
        document = DocumentLoaderFactory.load(file_path, document_id=document_id)

        # 2. Clean page texts if cleaning enabled
        if self.clean_text:
            cleaned_pages = []
            for page in document.pages:
                cleaned_str = self.cleaner.clean(page.text)
                cleaned_pages.append(
                    DocumentPage(
                        page_number=page.page_number,
                        text=cleaned_str,
                        metadata=page.metadata,
                    )
                )
            document = LoadedDocument(
                document_id=document.document_id,
                source=document.source,
                file_type=document.file_type,
                pages=cleaned_pages,
                metadata=document.metadata,
            )

        # 3. Chunk document with metadata retention
        chunks = self.chunker.chunk_document(document)

        return document, chunks
