"""
Pytest fixtures generating sample PDF, DOCX, TXT, and unsupported files for tests.
"""

import os
import tempfile
import pytest
import docx
from reportlab.pdfgen import canvas


def create_sample_pdf_file(filepath: str, pages_content: list[str]) -> str:
    """Helper to generate a multi-page PDF with extractable text using ReportLab."""
    c = canvas.Canvas(filepath)
    for idx, content in enumerate(pages_content):
        c.drawString(100, 700, content)
        c.showPage()
    c.save()
    return filepath


@pytest.fixture
def temp_dir():
    """Provides a temporary working directory for test files."""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield tmpdir


@pytest.fixture
def sample_pdf_path(temp_dir):
    """Generates a 2-page sample PDF file."""
    pdf_path = os.path.join(temp_dir, "sample_study_notes.pdf")
    pages_content = [
        "Page 1: Renewable Energy Fundamentals and Solar Photovoltaics.",
        "Page 2: Wind Turbine Mechanics and Grid Integration Systems.",
    ]
    return create_sample_pdf_file(pdf_path, pages_content)


@pytest.fixture
def sample_txt_path(temp_dir):
    """Generates a sample TXT file with extra whitespace and newlines."""
    txt_path = os.path.join(temp_dir, "sample_physics_notes.txt")
    content = (
        "Quantum Mechanics Notes\n\n\n"
        "1. Wave-Particle Duality\n"
        "   Light behaves as both waves   and particles.\n\n"
        "2. Heisenberg Uncertainty Principle\n"
        "   Position and momentum cannot both be known with absolute precision.\n"
    )
    with open(txt_path, "w", encoding="utf-8") as f:
        f.write(content)
    return txt_path


@pytest.fixture
def sample_docx_path(temp_dir):
    """Generates a sample DOCX file."""
    docx_path = os.path.join(temp_dir, "sample_biology_notes.docx")
    doc = docx.Document()
    doc.add_heading("Cell Biology Summary", level=1)
    doc.add_paragraph("Mitochondria is the powerhouse of the cell.")
    doc.add_paragraph("ATP is synthesized through cellular respiration.")

    table = doc.add_table(rows=2, cols=2)
    table.cell(0, 0).text = "Organelle"
    table.cell(0, 1).text = "Function"
    table.cell(1, 0).text = "Ribosome"
    table.cell(1, 1).text = "Protein synthesis"

    doc.save(docx_path)
    return docx_path


@pytest.fixture
def unsupported_file_path(temp_dir):
    """Generates an unsupported .xyz file."""
    file_path = os.path.join(temp_dir, "unknown_data.xyz")
    with open(file_path, "w") as f:
        f.write("Binary content")
    return file_path
