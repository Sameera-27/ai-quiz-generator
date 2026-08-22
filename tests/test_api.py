"""
Unit tests for FastAPI Backend API endpoints using TestClient.
"""

import io
import pytest
from unittest.mock import MagicMock
from fastapi.testclient import TestClient
from backend.main import app, state
from ai_llm.llm import QuizQuestion


@pytest.fixture
def client():
    # Reset global state for testing
    state.vector_store.clear()
    state.uploaded_files.clear()
    return TestClient(app)


def test_health_check(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["service"] == "AI Quiz Generator API"


def test_status_endpoint(client):
    response = client.get("/api/status")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ready"
    assert data["indexed_chunks"] == 0


def test_upload_document(client):
    content = b"Sensible heat storage stores thermal energy by raising temperature of liquid water."
    file_tuple = ("test_notes.txt", io.BytesIO(content), "text/plain")

    response = client.post("/api/upload", files={"file": file_tuple})
    assert response.status_code == 200
    data = response.json()
    assert data["filename"] == "test_notes.txt"
    assert data["chunks_count"] > 0
    assert data["total_indexed_chunks"] > 0


def test_generate_quiz_empty_index_error(client):
    response = client.post("/api/generate-quiz", json={"topic": "Sensible heat"})
    assert response.status_code == 400
    assert "No study materials indexed yet" in response.json()["detail"]


def test_generate_quiz_success(client, monkeypatch):
    # Upload document first
    content = b"Sensible heat storage stores thermal energy by raising temperature of liquid water."
    client.post("/api/upload", files={"file": ("notes.txt", io.BytesIO(content), "text/plain")})

    # Mock generator to avoid live LLM calls during unit tests
    mock_question = QuizQuestion(
        question="What is sensible heat storage?",
        options={
            "A": "Phase change storage",
            "B": "Raising temperature of medium",
            "C": "Direct light absorption",
            "D": "Nuclear reaction",
        },
        correct_answer="B",
        explanation="Sensible heat storage stores thermal energy by raising temperature of liquid water.",
        source="notes.txt, Page 1",
    )
    monkeypatch.setattr(state.generator, "generate_quiz", lambda topic, top_k=3: mock_question)

    response = client.post("/api/generate-quiz", json={"topic": "Sensible heat"})
    assert response.status_code == 200
    data = response.json()
    assert data["question"] == "What is sensible heat storage?"
    assert data["correct_answer"] == "B"
    assert data["options"]["B"] == "Raising temperature of medium"
    assert data["source"] == "notes.txt, Page 1"
