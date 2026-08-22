"""
Unit tests for PDF, DOCX, TXT loaders and DocumentLoaderFactory.
"""

import pytest
from ai_llm.loaders import PDFLoader, DOCXLoader, TXTLoader, DocumentLoaderFactory
from ai_llm.exceptions import UnsupportedFileTypeError, DocumentLoadError


def test_pdf_loader(sample_pdf_path):
    loader = PDFLoader()
    doc = loader.load(sample_pdf_path, document_id="doc_pdf_test")

    assert doc.document_id == "doc_pdf_test"
    assert doc.file_type == "pdf"
    assert len(doc.pages) == 2
    assert doc.pages[0].page_number == 1
    assert doc.pages[1].page_number == 2
    assert "Renewable Energy" in doc.pages[0].text
    assert "Wind Turbine" in doc.pages[1].text
    assert doc.metadata["total_pages"] == 2


def test_docx_loader(sample_docx_path):
    loader = DOCXLoader()
    doc = loader.load(sample_docx_path, document_id="doc_docx_test")

    assert doc.document_id == "doc_docx_test"
    assert doc.file_type == "docx"
    assert len(doc.pages) == 1
    assert "Mitochondria" in doc.full_text
    assert "Ribosome" in doc.full_text
    assert "Protein synthesis" in doc.full_text


def test_txt_loader(sample_txt_path):
    loader = TXTLoader()
    doc = loader.load(sample_txt_path, document_id="doc_txt_test")

    assert doc.document_id == "doc_txt_test"
    assert doc.file_type == "txt"
    assert len(doc.pages) == 1
    assert "Quantum Mechanics" in doc.full_text
    assert doc.metadata["encoding"] == "utf-8"


def test_loader_factory_resolution(sample_pdf_path, sample_docx_path, sample_txt_path):
    pdf_loader = DocumentLoaderFactory.get_loader(sample_pdf_path)
    docx_loader = DocumentLoaderFactory.get_loader(sample_docx_path)
    txt_loader = DocumentLoaderFactory.get_loader(sample_txt_path)

    assert isinstance(pdf_loader, PDFLoader)
    assert isinstance(docx_loader, DOCXLoader)
    assert isinstance(txt_loader, TXTLoader)


def test_unsupported_file_type(unsupported_file_path):
    with pytest.raises(UnsupportedFileTypeError) as excinfo:
        DocumentLoaderFactory.load(unsupported_file_path)

    assert "Unsupported file type" in str(excinfo.value)
    assert ".xyz" in str(excinfo.value)


def test_missing_file_error():
    loader = TXTLoader()
    with pytest.raises(DocumentLoadError) as excinfo:
        loader.load("non_existent_file.txt")

    assert "File not found" in str(excinfo.value)
