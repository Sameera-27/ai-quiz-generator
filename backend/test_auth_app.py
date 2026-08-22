import pytest
from unittest.mock import patch
import sqlite3
import json
from backend.app import app

# SQLite mock connection wrapper to run tests without a real MySQL server
class SQLiteCursorWrapper:
    def __init__(self, sqlite_cursor):
        self.cursor = sqlite_cursor

    def execute(self, query, params=None):
        query = query.replace("%s", "?")
        if params is None:
            self.cursor.execute(query)
        else:
            if not isinstance(params, (list, tuple)):
                params = (params,)
            self.cursor.execute(query, params)

    def fetchone(self):
        row = self.cursor.fetchone()
        if row is None:
            return None
        return dict(row)

    def fetchall(self):
        rows = self.cursor.fetchall()
        return [dict(row) for row in rows]

    @property
    def lastrowid(self):
        return self.cursor.lastrowid

    def close(self):
        self.cursor.close()

class SQLiteConnectionWrapper:
    def __init__(self):
        self.conn = sqlite3.connect(":memory:", check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self._initialize_schema()

    def _initialize_schema(self):
        cursor = self.conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL
            )
        """)
        self.conn.commit()

    def cursor(self, dictionary=False):
        return SQLiteCursorWrapper(self.conn.cursor())

    def commit(self):
        self.conn.commit()

    def rollback(self):
        self.conn.rollback()

    def close(self):
        # Prevent closing the in-memory database during query executions
        pass

    def is_connected(self):
        return True

# Shared test database connection
_mock_db = SQLiteConnectionWrapper()

@pytest.fixture(autouse=True)
def mock_db_connection():
    """Patches get_db_connection to return the sqlite connection wrapper."""
    with patch("database.queries.get_db_connection", return_value=_mock_db):
        yield

@pytest.fixture
def client():
    """Flask test client fixture."""
    app.config["TESTING"] = True
    app.config["JWT_SECRET_KEY"] = "test-secret-key-12345"
    with app.test_client() as client:
        yield client

# =======================================================
# VERIFICATION SCENARIOS
# =======================================================

def test_scenario_1_health_check(client):
    """1. GET /api/health succeeds."""
    response = client.get("/api/health")
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data == {
        "success": True,
        "message": "API is running"
    }

def test_scenario_2_get_register_fails(client):
    """2. GET /api/auth/register should return 405 Method Not Allowed."""
    response = client.get("/api/auth/register")
    assert response.status_code == 405

def test_scenario_3_register_success(client):
    """3. POST /api/auth/register with valid JSON succeeds."""
    payload = {
        "name": "Test User",
        "email": "test@example.com",
        "password": "Test@123"
    }
    response = client.post("/api/auth/register", json=payload)
    assert response.status_code == 201
    data = json.loads(response.data)
    assert "token" in data
    assert data["user"] == {
        "id": "user_1",
        "name": "Test User",
        "email": "test@example.com"
    }

def test_scenario_4_register_duplicate_fails(client):
    """4. POST /api/auth/register with duplicate email fails safely (409)."""
    payload = {
        "name": "Duplicate User",
        "email": "test@example.com",
        "password": "Password123"
    }
    response = client.post("/api/auth/register", json=payload)
    assert response.status_code == 409
    data = json.loads(response.data)
    assert data["error"] == "DUPLICATE_EMAIL"

def test_scenario_5_login_success(client):
    """5. POST /api/auth/login with correct password succeeds (200)."""
    payload = {
        "email": "test@example.com",
        "password": "Test@123"
    }
    response = client.post("/api/auth/login", json=payload)
    assert response.status_code == 200
    data = json.loads(response.data)
    assert "token" in data
    assert data["user"] == {
        "id": "user_1",
        "name": "Test User",
        "email": "test@example.com"
    }

def test_scenario_6_login_incorrect_password_fails(client):
    """6. POST /api/auth/login with incorrect password fails safely (401)."""
    payload = {
        "email": "test@example.com",
        "password": "wrongpassword"
    }
    response = client.post("/api/auth/login", json=payload)
    assert response.status_code == 401
    data = json.loads(response.data)
    assert data["error"] == "INVALID_CREDENTIALS"
