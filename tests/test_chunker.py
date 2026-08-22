"""
Unit tests for DocumentChunker.
"""

import pytest
from ai_llm.chunker import DocumentChunker
from ai_llm.models import LoadedDocument, DocumentPage


def test_chunk_document_basic():
    long_text = "Word " * 300  # ~1500 chars
    doc = LoadedDocument(
        document_id="doc_test_100",
        source="notes.txt",
        file_type="txt",
        pages=[
            DocumentPage(page_number=1, text=long_text, metadata={"source": "notes.txt"}),
        ],
    )

    chunker = DocumentChunker(chunk_size=500, chunk_overlap=50)
    chunks = chunker.chunk_document(doc)

    assert len(chunks) > 1
    for chunk in chunks:
        assert len(chunk.text) <= 500
        assert chunk.document_id == "doc_test_100"
        assert chunk.source == "notes.txt"
        assert chunk.page == 1
        assert chunk.chunk_id.startswith("doc_test_100_chunk_")
        assert "document_id" in chunk.metadata
        assert "chunk_id" in chunk.metadata


def test_page_level_metadata_retention():
    doc = LoadedDocument(
        document_id="doc_multi_page",
        source="course_handout.pdf",
        file_type="pdf",
        pages=[
            DocumentPage(page_number=1, text="This is text from page 1.", metadata={}),
            DocumentPage(page_number=2, text="This is text from page 2.", metadata={}),
        ],
    )

    chunker = DocumentChunker(chunk_size=500, chunk_overlap=50)
    chunks = chunker.chunk_document(doc)

    assert len(chunks) == 2
    assert chunks[0].page == 1
    assert chunks[0].chunk_id == "doc_multi_page_chunk_001"
    assert chunks[1].page == 2
    assert chunks[1].chunk_id == "doc_multi_page_chunk_002"


def test_invalid_chunk_params():
    with pytest.raises(ValueError):
        DocumentChunker(chunk_size=-100, chunk_overlap=50)

    with pytest.raises(ValueError):
        DocumentChunker(chunk_size=500, chunk_overlap=600)
