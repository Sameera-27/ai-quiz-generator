"""
Unit tests for Phase 4: RAG LLM Quiz Generator and Parser/Validator.
"""

import pytest
from unittest.mock import MagicMock
from ai_llm.llm import parse_and_validate_mcq, QuizQuestion, QuizGenerator, OllamaLLM
from ai_llm.models import DocumentChunk, SearchResult


def test_parse_and_validate_mcq_success():
    raw_response = """
Question:
What medium is commonly used to store sensible heat?

A. Liquid water
B. Solar photons
C. Air friction
D. Quantum vacuum

Correct Answer:
A

Explanation:
According to the context, sensible heat storage materials include liquid water, rock beds, molten salt, and concrete.

Source:
demo_renewable_energy.pdf, Page 1
    """

    is_valid, parsed, err_msg = parse_and_validate_mcq(raw_response)
    assert is_valid is True
    assert err_msg == ""
    assert parsed["question"] == "What medium is commonly used to store sensible heat?"
    assert parsed["options"]["A"] == "Liquid water"
    assert parsed["options"]["B"] == "Solar photons"
    assert parsed["options"]["C"] == "Air friction"
    assert parsed["options"]["D"] == "Quantum vacuum"
    assert parsed["correct_answer"] == "A"
    assert "sensible heat storage materials include liquid water" in parsed["explanation"]


def test_parse_and_validate_mcq_malformed():
    raw_response = "Invalid response without question or options."
    is_valid, parsed, err_msg = parse_and_validate_mcq(raw_response)
    assert is_valid is False
    assert "Expected 4 options" in err_msg or "Question missing" in err_msg


def test_quiz_generator_pipeline():
    mock_retriever = MagicMock()
    mock_chunk = DocumentChunk(
        chunk_id="c1",
        document_id="doc1",
        source="Unit-1.pdf",
        page=3,
        chunk_index=0,
        text="Sensible heat storage stores thermal energy by raising temperature of medium.",
    )
    mock_retriever.retrieve.return_value = [
        SearchResult(chunk=mock_chunk, score=0.89, rank=1)
    ]

    mock_llm = MagicMock()
    mock_llm.generate.return_value = """
Question:
What does sensible heat storage do?

A. Absorbs phase change energy
B. Stores thermal energy by raising temperature of a medium
C. Direct photon conversion
D. Mechanical kinetic transfer

Correct Answer:
B

Explanation:
Sensible heat storage stores energy by raising the temperature of a solid or liquid medium.
    """

    generator = QuizGenerator(retriever=mock_retriever, llm=mock_llm)
    mcq = generator.generate_quiz(topic="Sensible heat", top_k=1)

    assert isinstance(mcq, QuizQuestion)
    assert mcq.correct_answer == "B"
    assert mcq.source == "Unit-1.pdf, Page 3"
    assert "Stores thermal energy by raising temperature" in mcq.options["B"]
