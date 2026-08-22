"""
End-to-end integration tests for DocumentProcessor.
"""

from ai_llm.pipeline import DocumentProcessor


def test_process_pdf_file(sample_pdf_path):
    processor = DocumentProcessor(chunk_size=300, chunk_overlap=30)
    doc, chunks = processor.process_file(sample_pdf_path, document_id="doc_pipe_pdf")

    assert doc.document_id == "doc_pipe_pdf"
    assert doc.file_type == "pdf"
    assert len(chunks) >= 2
    assert chunks[0].page == 1
    assert chunks[0].metadata["source"] == doc.source


def test_process_docx_file(sample_docx_path):
    processor = DocumentProcessor(chunk_size=400, chunk_overlap=50)
    doc, chunks = processor.process_file(sample_docx_path, document_id="doc_pipe_docx")

    assert doc.file_type == "docx"
    assert len(chunks) >= 1
    assert "Mitochondria" in chunks[0].text or "Cell Biology" in chunks[0].text


def test_process_txt_file(sample_txt_path):
    processor = DocumentProcessor(chunk_size=200, chunk_overlap=20)
    doc, chunks = processor.process_file(sample_txt_path, document_id="doc_pipe_txt")

    assert doc.file_type == "txt"
    assert len(chunks) >= 1
    # Verify cleaned text has no 3+ consecutive newlines
    for chunk in chunks:
        assert "\n\n\n" not in chunk.text
