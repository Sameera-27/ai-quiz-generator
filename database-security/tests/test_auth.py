import pytest
from unittest.mock import patch
from flask import Flask
from flask_jwt_extended import JWTManager, decode_token
from security.password import hash_password, verify_password
from security.auth import register_user, authenticate_user, create_user_token, get_current_user_id
from security.authorization import can_access_document, can_access_quiz, can_access_result


@pytest.fixture
def app():
    """Create a minimal Flask test application for JWT testing."""
    test_app = Flask(__name__)
    test_app.config["JWT_SECRET_KEY"] = "test-secret-key-12345-very-secure-32bytes-long"
    JWTManager(test_app)
    return test_app


# =======================================================
# PASSWORD SECURITY TESTS
# =======================================================

def test_password_hashing_and_verification():
    raw_password = "SecurePassword123!"
    hashed = hash_password(raw_password)

    # Hash should not be the plain text
    assert hashed != raw_password
    assert len(hashed) > 20

    # Verification should succeed with correct password
    assert verify_password(raw_password, hashed) is True

    # Verification should fail with incorrect password
    assert verify_password("WrongPassword123!", hashed) is False


def test_password_empty_handling():
    with pytest.raises(ValueError):
        hash_password("")
    assert verify_password("", "some_hash") is False


# =======================================================
# REGISTRATION & AUTHENTICATION TESTS
# =======================================================

@patch("security.auth.create_user")
@patch("security.auth.get_user_by_email")
def test_register_user_success(mock_get_email, mock_create):
    mock_get_email.return_value = None
    mock_create.return_value = 101

    result = register_user("Test User", "test@example.com", "Password123")
    assert result["success"] is True
    assert result["user"]["user_id"] == 101
    assert result["user"]["name"] == "Test User"
    assert result["user"]["email"] == "test@example.com"


def test_register_user_missing_fields():
    result = register_user("", "test@example.com", "Password123")
    assert result["success"] is False
    assert "Name is required" in result["error"]


@patch("security.auth.get_user_by_email")
def test_register_user_duplicate_email(mock_get_email):
    mock_get_email.return_value = {"user_id": 1, "email": "test@example.com"}

    result = register_user("Test User", "test@example.com", "Password123")
    assert result["success"] is False
    assert "already registered" in result["error"]


@patch("security.auth.get_user_by_email")
def test_authenticate_user_success(mock_get_email, app):
    hashed_pw = hash_password("ValidPassword123")
    mock_get_email.return_value = {
        "user_id": 42,
        "name": "Alice",
        "email": "alice@example.com",
        "password_hash": hashed_pw,
    }

    result = authenticate_user("alice@example.com", "ValidPassword123")
    assert result["success"] is True
    assert result["user"]["user_id"] == 42
    assert result["user"]["name"] == "Alice"
    assert "password_hash" not in result["user"]


@patch("security.auth.get_user_by_email")
def test_authenticate_user_invalid_password(mock_get_email):
    hashed_pw = hash_password("ValidPassword123")
    mock_get_email.return_value = {
        "user_id": 42,
        "name": "Alice",
        "email": "alice@example.com",
        "password_hash": hashed_pw,
    }

    result = authenticate_user("alice@example.com", "IncorrectPassword")
    assert result["success"] is False
    assert "Invalid email or password" in result["error"]


@patch("security.auth.get_user_by_email")
def test_authenticate_user_nonexistent_email(mock_get_email):
    mock_get_email.return_value = None

    result = authenticate_user("nonexistent@example.com", "Password123")
    assert result["success"] is False
    assert "Invalid email or password" in result["error"]


# =======================================================
# JWT TOKEN TESTS
# =======================================================

def test_create_user_token(app):
    with app.test_request_context():
        token = create_user_token(user_id=42)
        assert token is not None
        decoded = decode_token(token)
        assert decoded["sub"] == "42"


def test_get_current_user_id(app):
    with app.test_request_context():
        with patch("security.auth.get_jwt_identity", return_value="42"):
            user_id = get_current_user_id()
            assert user_id == 42


# =======================================================
# AUTHORIZATION & RESOURCE OWNERSHIP TESTS
# =======================================================

@patch("security.authorization.get_document_by_id")
def test_can_access_document(mock_get_doc):
    # Owner access allowed
    mock_get_doc.return_value = {"document_id": 10, "user_id": 1}
    assert can_access_document(user_id=1, document_id=10) is True

    # Other user denied
    assert can_access_document(user_id=2, document_id=10) is False

    # Non-existent document denied
    mock_get_doc.return_value = None
    assert can_access_document(user_id=1, document_id=999) is False


@patch("security.authorization.get_quiz_by_id")
def test_can_access_quiz(mock_get_quiz):
    # Owner access allowed
    mock_get_quiz.return_value = {"quiz_id": 5, "user_id": 1, "document_id": 10}
    assert can_access_quiz(user_id=1, quiz_id=5) is True

    # Other user denied
    assert can_access_quiz(user_id=2, quiz_id=5) is False

    # Non-existent quiz denied
    mock_get_quiz.return_value = None
    assert can_access_quiz(user_id=1, quiz_id=999) is False


@patch("security.authorization.get_result_by_id")
def test_can_access_result(mock_get_result):
    # Owner access allowed
    mock_get_result.return_value = {"result_id": 20, "user_id": 1, "quiz_id": 5}
    assert can_access_result(user_id=1, result_id=20) is True

    # Other user denied
    assert can_access_result(user_id=2, result_id=20) is False

    # Non-existent result denied
    mock_get_result.return_value = None
    assert can_access_result(user_id=1, result_id=999) is False
