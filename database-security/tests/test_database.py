import pytest
from unittest.mock import MagicMock, patch
from mysql.connector import Error
from database.queries import (
    create_user,
    get_user_by_id,
    get_user_by_email,
    create_document,
    get_document_by_id,
    get_documents_by_user,
    create_quiz,
    get_quiz_by_id,
    get_quizzes_by_user,
    get_quizzes_by_document,
    create_question,
    get_question_by_id,
    create_result,
    get_result_by_id,
    get_results_by_user,
    get_results_by_quiz,
)


# =======================================================
# 1. USER CREATION & DUPLICATE TESTS
# =======================================================

@patch("database.queries.get_db_connection")
def test_valid_user_creation(mock_get_conn):
    mock_conn = MagicMock()
    mock_cursor = MagicMock()
    mock_get_conn.return_value = mock_conn
    mock_conn.cursor.return_value = mock_cursor
    mock_cursor.lastrowid = 1

    user_id = create_user("Alice Smith", "alice@example.com", "scrypt:hash_value_123")

    assert user_id == 1
    # Check parameterized query
    query, params = mock_cursor.execute.call_args[0]
    assert "INSERT INTO users" in query
    assert params == ("Alice Smith", "alice@example.com", "scrypt:hash_value_123")
    mock_conn.commit.assert_called_once()


@patch("database.queries.get_db_connection")
def test_user_creation_duplicate_email_error(mock_get_conn):
    mock_conn = MagicMock()
    mock_cursor = MagicMock()
    mock_get_conn.return_value = mock_conn
    mock_conn.cursor.return_value = mock_cursor
    mock_cursor.execute.side_effect = Error(msg="Duplicate entry for key 'email'", errno=1062)

    with pytest.raises(Error) as exc_info:
        create_user("Alice", "alice@example.com", "hash123")

    assert exc_info.value.errno == 1062
    mock_conn.rollback.assert_called_once()


@patch("database.queries.get_db_connection")
def test_get_user_by_id(mock_get_conn):
    mock_conn = MagicMock()
    mock_cursor = MagicMock()
    mock_get_conn.return_value = mock_conn
    mock_conn.cursor.return_value = mock_cursor
    mock_cursor.fetchone.return_value = {"user_id": 1, "name": "Alice", "email": "alice@example.com"}

    user = get_user_by_id(1)
    assert user["user_id"] == 1
    assert "SELECT user_id, name, email FROM users WHERE user_id = %s" in mock_cursor.execute.call_args[0][0]
    assert mock_cursor.execute.call_args[0][1] == (1,)


@patch("database.queries.get_db_connection")
def test_get_user_by_email(mock_get_conn):
    mock_conn = MagicMock()
    mock_cursor = MagicMock()
    mock_get_conn.return_value = mock_conn
    mock_conn.cursor.return_value = mock_cursor
    mock_cursor.fetchone.return_value = {"user_id": 1, "name": "Alice", "email": "alice@example.com", "password_hash": "hash"}

    user = get_user_by_email("alice@example.com")
    assert user["email"] == "alice@example.com"
    assert "SELECT user_id, name, email, password_hash FROM users WHERE email = %s" in mock_cursor.execute.call_args[0][0]
    assert mock_cursor.execute.call_args[0][1] == ("alice@example.com",)


# =======================================================
# 2. DOCUMENT CREATION & RETRIEVAL TESTS
# =======================================================

@patch("database.queries.get_db_connection")
def test_document_creation(mock_get_conn):
    mock_conn = MagicMock()
    mock_cursor = MagicMock()
    mock_get_conn.return_value = mock_conn
    mock_conn.cursor.return_value = mock_cursor
    mock_cursor.lastrowid = 10

    doc_id = create_document(
        user_id=1,
        file_name="operating_systems.pdf",
        file_type="pdf",
        extracted_text="Chapter 1: Process Management...",
    )

    assert doc_id == 10
    query, params = mock_cursor.execute.call_args[0]
    assert "INSERT INTO documents" in query
    assert params == (1, "operating_systems.pdf", "pdf", "Chapter 1: Process Management...")
    mock_conn.commit.assert_called_once()


@patch("database.queries.get_db_connection")
def test_get_document_by_id(mock_get_conn):
    mock_conn = MagicMock()
    mock_cursor = MagicMock()
    mock_get_conn.return_value = mock_conn
    mock_conn.cursor.return_value = mock_cursor
    mock_cursor.fetchone.return_value = {
        "document_id": 10,
        "user_id": 1,
        "file_name": "notes.pdf",
        "file_type": "pdf",
        "extracted_text": "text",
    }

    doc = get_document_by_id(10)
    assert doc["document_id"] == 10
    assert mock_cursor.execute.call_args[0][1] == (10,)


@patch("database.queries.get_db_connection")
def test_get_documents_by_user(mock_get_conn):
    mock_conn = MagicMock()
    mock_cursor = MagicMock()
    mock_get_conn.return_value = mock_conn
    mock_conn.cursor.return_value = mock_cursor
    mock_cursor.fetchall.return_value = [{"document_id": 10}, {"document_id": 11}]

    docs = get_documents_by_user(1)
    assert len(docs) == 2
    assert mock_cursor.execute.call_args[0][1] == (1,)


# =======================================================
# 3. QUIZ CREATION & QUESTION ATTACHMENT TESTS
# =======================================================

@patch("database.queries.get_db_connection")
@patch("database.queries.get_document_by_id")
def test_quiz_creation_with_questions(mock_get_doc, mock_get_conn):
    # Document belongs to user 1
    mock_get_doc.return_value = {"document_id": 10, "user_id": 1}

    mock_conn = MagicMock()
    mock_cursor = MagicMock()
    mock_get_conn.return_value = mock_conn
    mock_conn.cursor.return_value = mock_cursor
    mock_cursor.lastrowid = 5

    questions = [
        {
            "question": "What is a deadlock?",
            "options": ["Resource starvation", "Circular wait condition", "Memory leak", "Thread pause"],
            "correct_answer": "Circular wait condition",
            "explanation": "Deadlock occurs when processes are waiting on circular dependencies.",
        }
    ]

    quiz_id = create_quiz(user_id=1, document_id=10, questions=questions)

    assert quiz_id == 5
    assert mock_cursor.execute.call_count == 2  # 1 quiz header + 1 question
    mock_conn.commit.assert_called_once()


@patch("database.queries.get_document_by_id")
def test_user_cannot_create_quiz_from_another_users_document(mock_get_doc):
    # Document belongs to User 2
    mock_get_doc.return_value = {"document_id": 10, "user_id": 2}

    # User 1 attempts to create quiz using User 2's document
    with pytest.raises(PermissionError) as exc_info:
        create_quiz(user_id=1, document_id=10, questions=[])

    assert "Access denied" in str(exc_info.value)


@patch("database.queries.get_document_by_id")
def test_create_quiz_nonexistent_document(mock_get_doc):
    mock_get_doc.return_value = None

    with pytest.raises(ValueError) as exc_info:
        create_quiz(user_id=1, document_id=999, questions=[])

    assert "does not exist" in str(exc_info.value)


@patch("database.queries.get_db_connection")
def test_get_quiz_by_id_reconstructs_questions(mock_get_conn):
    mock_conn = MagicMock()
    mock_cursor = MagicMock()
    mock_get_conn.return_value = mock_conn
    mock_conn.cursor.return_value = mock_cursor

    mock_cursor.fetchone.return_value = {"quiz_id": 5, "user_id": 1, "document_id": 10}
    mock_cursor.fetchall.return_value = [
        {
            "question_id": 101,
            "quiz_id": 5,
            "question": "What is Python?",
            "options": '["Language", "Snake", "Game", "OS"]',
            "correct_answer": "Language",
            "explanation": "A high-level programming language.",
        }
    ]

    quiz = get_quiz_by_id(5)
    assert quiz is not None
    assert quiz["quiz_id"] == 5
    assert quiz["user_id"] == 1
    assert quiz["document_id"] == 10
    assert len(quiz["questions"]) == 1
    assert quiz["questions"][0]["question_id"] == 101
    assert quiz["questions"][0]["options"] == ["Language", "Snake", "Game", "OS"]


@patch("database.queries.get_db_connection")
def test_create_question_standalone(mock_get_conn):
    mock_conn = MagicMock()
    mock_cursor = MagicMock()
    mock_get_conn.return_value = mock_conn
    mock_conn.cursor.return_value = mock_cursor
    mock_cursor.lastrowid = 105

    q_id = create_question(
        quiz_id=5,
        question="What is 2+2?",
        options=["3", "4", "5"],
        correct_answer="4",
        explanation="Basic arithmetic",
    )

    assert q_id == 105
    query, params = mock_cursor.execute.call_args[0]
    assert "INSERT INTO questions" in query
    assert params[0] == 5
    assert params[1] == "What is 2+2?"
    assert params[2] == '["3", "4", "5"]'
    mock_conn.commit.assert_called_once()


# =======================================================
# 4. RESULT CREATION & VALIDATION TESTS
# =======================================================

@patch("database.queries.get_db_connection")
def test_valid_result_creation(mock_get_conn):
    mock_conn = MagicMock()
    mock_cursor = MagicMock()
    mock_get_conn.return_value = mock_conn
    mock_conn.cursor.return_value = mock_cursor
    mock_cursor.lastrowid = 20

    result_id = create_result(user_id=1, quiz_id=5, score=8, total=10, percentage=80.0)

    assert result_id == 20
    query, params = mock_cursor.execute.call_args[0]
    assert "INSERT INTO results" in query
    assert params == (1, 5, 8, 10, 80.0)
    mock_conn.commit.assert_called_once()


def test_invalid_result_negative_score():
    with pytest.raises(ValueError) as exc:
        create_result(user_id=1, quiz_id=5, score=-1, total=10, percentage=0.0)
    assert "negative" in str(exc.value)


def test_invalid_result_zero_or_negative_total():
    with pytest.raises(ValueError) as exc:
        create_result(user_id=1, quiz_id=5, score=0, total=0, percentage=0.0)
    assert "greater than 0" in str(exc.value)


def test_invalid_result_score_greater_than_total():
    with pytest.raises(ValueError) as exc:
        create_result(user_id=1, quiz_id=5, score=12, total=10, percentage=120.0)
    assert "greater than total" in str(exc.value)


def test_invalid_result_percentage_out_of_range():
    with pytest.raises(ValueError) as exc:
        create_result(user_id=1, quiz_id=5, score=5, total=10, percentage=150.0)
    assert "between 0 and 100" in str(exc.value)

    with pytest.raises(ValueError) as exc:
        create_result(user_id=1, quiz_id=5, score=5, total=10, percentage=-5.0)
    assert "between 0 and 100" in str(exc.value)


# =======================================================
# 5. SQL INJECTION SECURITY TESTS
# =======================================================

@patch("database.queries.get_db_connection")
def test_sql_parameterization_resilient_to_injection_payloads(mock_get_conn):
    mock_conn = MagicMock()
    mock_cursor = MagicMock()
    mock_get_conn.return_value = mock_conn
    mock_conn.cursor.return_value = mock_cursor
    mock_cursor.lastrowid = 99

    # Malicious payload in user input
    injection_email = "admin@example.com' OR '1'='1"
    create_user(name="Attacker", email=injection_email, password_hash="pass")

    query, params = mock_cursor.execute.call_args[0]
    # Verify %s placeholder was used and payload was passed as literal tuple element
    assert "VALUES (%s, %s, %s)" in query
    assert params[1] == injection_email
