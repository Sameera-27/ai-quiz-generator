"""
Pydantic data models for documents, pages, chunks, and search results.
"""

from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field


class DocumentPage(BaseModel):
    """
    Represents a single page or section of a document.
    """
    page_number: Optional[int] = Field(
        default=None,
        description="1-indexed page number if available"
    )
    text: str = Field(
        ...,
        description="Extracted raw or cleaned text for this page"
    )
    metadata: Dict[str, Any] = Field(
        default_factory=dict,
        description="Additional page-level metadata"
    )


class LoadedDocument(BaseModel):
    """
    Represents an entire document extracted from source file.
    """
    document_id: str = Field(
        ...,
        description="Unique identifier for the document"
    )
    source: str = Field(
        ...,
        description="Original source path or filename"
    )
    file_type: str = Field(
        ...,
        description="File extension/type (pdf, docx, txt)"
    )
    pages: List[DocumentPage] = Field(
        default_factory=list,
        description="List of pages contained in the document"
    )
    metadata: Dict[str, Any] = Field(
        default_factory=dict,
        description="Global document-level metadata"
    )

    @property
    def full_text(self) -> str:
        """
        Combine text from all pages with double newlines.
        """
        return "\n\n".join(page.text for page in self.pages if page.text.strip())


class DocumentChunk(BaseModel):
    """
    Represents a single processed chunk ready for embedding/vectorization.
    """
    chunk_id: str = Field(
        ...,
        description="Unique chunk identifier, e.g., doc123_chunk_001"
    )
    document_id: str = Field(
        ...,
        description="ID of the parent document"
    )
    source: str = Field(
        ...,
        description="Source document name or path"
    )
    page: Optional[int] = Field(
        default=None,
        description="Originating page number (1-indexed) if page-aware"
    )
    chunk_index: int = Field(
        ...,
        description="0-indexed position of chunk in the sequence"
    )
    text: str = Field(
        ...,
        description="Text content of the chunk"
    )
    metadata: Dict[str, Any] = Field(
        default_factory=dict,
        description="Combined chunk metadata (document_id, source, page, chunk_id, etc.)"
    )


class SearchResult(BaseModel):
    """
    Represents a retrieved document chunk matched from FAISS vector search.
    """
    chunk: DocumentChunk = Field(
        ...,
        description="The matched DocumentChunk instance containing text and metadata"
    )
    score: float = Field(
        ...,
        description="Similarity score (Cosine Similarity range 0.0 to 1.0)"
    )
    rank: int = Field(
        ...,
        description="1-indexed rank order in search results"
    )
