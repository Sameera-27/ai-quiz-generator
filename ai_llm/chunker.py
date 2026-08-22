"""
Configurable, page-aware text chunking engine.
"""

from typing import List, Optional, Sequence
from langchain_text_splitters import RecursiveCharacterTextSplitter
from ai_llm.models import LoadedDocument, DocumentChunk


class DocumentChunker:
    """
    Chunks documents using LangChain's RecursiveCharacterTextSplitter while
    preserving document, source, and page-level metadata on every chunk.
    """

    DEFAULT_CHUNK_SIZE = 1000
    DEFAULT_CHUNK_OVERLAP = 200
    DEFAULT_SEPARATORS: Sequence[str] = ("\n\n", "\n", " ", "")

    def __init__(
        self,
        chunk_size: int = DEFAULT_CHUNK_SIZE,
        chunk_overlap: int = DEFAULT_CHUNK_OVERLAP,
        separators: Optional[Sequence[str]] = None,
    ):
        """
        Initialize chunker with configurable size and overlap parameters.

        Args:
            chunk_size: Max character count per chunk.
            chunk_overlap: Overlapping character count between consecutive chunks.
            separators: Priority list of character separators for split logic.
        """
        if chunk_size <= 0:
            raise ValueError(f"chunk_size must be positive, got {chunk_size}")
        if chunk_overlap < 0:
            raise ValueError(f"chunk_overlap cannot be negative, got {chunk_overlap}")
        if chunk_overlap >= chunk_size:
            raise ValueError(
                f"chunk_overlap ({chunk_overlap}) must be smaller than chunk_size ({chunk_size})"
            )

        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.separators = list(separators) if separators else list(self.DEFAULT_SEPARATORS)

        self._splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.chunk_size,
            chunk_overlap=self.chunk_overlap,
            separators=self.separators,
        )

    def chunk_document(self, document: LoadedDocument) -> List[DocumentChunk]:
        """
        Process a LoadedDocument and split its pages into chunks with metadata.

        Args:
            document: Cleaned LoadedDocument instance.

        Returns:
            List of DocumentChunk instances with rich metadata.
        """
        chunks: List[DocumentChunk] = []
        global_chunk_index = 0

        for page in document.pages:
            if not page.text or not page.text.strip():
                continue

            page_text_chunks = self._splitter.split_text(page.text)

            for text_chunk in page_text_chunks:
                global_chunk_index += 1
                chunk_id = f"{document.document_id}_chunk_{global_chunk_index:03d}"

                chunk_metadata = {
                    "document_id": document.document_id,
                    "source": document.source,
                    "file_type": document.file_type,
                    "page": page.page_number,
                    "chunk_id": chunk_id,
                    "chunk_index": global_chunk_index,
                    "chunk_size": len(text_chunk),
                }
                # Include document level metadata if present
                if document.metadata:
                    for k, v in document.metadata.items():
                        if k not in chunk_metadata:
                            chunk_metadata[k] = v

                chunks.append(
                    DocumentChunk(
                        chunk_id=chunk_id,
                        document_id=document.document_id,
                        source=document.source,
                        page=page.page_number,
                        chunk_index=global_chunk_index,
                        text=text_chunk,
                        metadata=chunk_metadata,
                    )
                )

        return chunks
