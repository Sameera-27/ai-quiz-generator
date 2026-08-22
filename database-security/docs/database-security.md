# Database & Security Module Documentation

This module contains the MySQL database persistence layer, authentication utilities, and authorization ownership checks for the **AI Quiz Generator** project.

> **Note**: This branch implements exclusively the database schema, query functions, password security, JWT helper functions, and ownership authorization. It does **not** implement Flask web routes, React UI pages, or the LLM generation service.

---

## 1. Exact Data Model Specification

The system models exactly **5 conceptual entities**:

```
[ users ] (1) ───< (M) [ documents ] (1) ───< (M) [ quizzes ] (1) ───< (M) [ questions ]
   │                                                    │
   │ (1)                                                │ (1)
   ▼                                                    ▼
[ results ] >───────────────────────────────────────────┘
```

### Table Definitions & Fields

1. **`users`**
   * `user_id`: `INT AUTO_INCREMENT PRIMARY KEY`
   * `name`: `VARCHAR(100) NOT NULL`
   * `email`: `VARCHAR(150) NOT NULL UNIQUE`
   * `password_hash`: `VARCHAR(255) NOT NULL`

2. **`documents`**
   * `document_id`: `INT AUTO_INCREMENT PRIMARY KEY`
   * `user_id`: `INT NOT NULL` (`FOREIGN KEY` -> `users.user_id` `ON DELETE CASCADE`)
   * `file_name`: `VARCHAR(255) NOT NULL`
   * `file_type`: `VARCHAR(50) NOT NULL` (e.g. `'pdf'`, `'docx'`)
   * `extracted_text`: `LONGTEXT NOT NULL`

3. **`quizzes`**
   * `quiz_id`: `INT AUTO_INCREMENT PRIMARY KEY`
   * `user_id`: `INT NOT NULL` (`FOREIGN KEY` -> `users.user_id` `ON DELETE CASCADE`)
   * `document_id`: `INT NOT NULL` (`FOREIGN KEY` -> `documents.document_id` `ON DELETE CASCADE`)

4. **`questions`**
   * `question_id`: `INT AUTO_INCREMENT PRIMARY KEY`
   * `quiz_id`: `INT NOT NULL` (`FOREIGN KEY` -> `quizzes.quiz_id` `ON DELETE CASCADE`)
   * `question`: `TEXT NOT NULL`
   * `options`: `JSON NOT NULL` (stores `options[]` as a native JSON array)
   * `correct_answer`: `TEXT NOT NULL`
   * `explanation`: `TEXT NULL`

5. **`results`**
   * `result_id`: `INT AUTO_INCREMENT PRIMARY KEY`
   * `user_id`: `INT NOT NULL` (`FOREIGN KEY` -> `users.user_id` `ON DELETE CASCADE`)
   * `quiz_id`: `INT NOT NULL` (`FOREIGN KEY` -> `quizzes.quiz_id` `ON DELETE CASCADE`)
   * `score`: `INT NOT NULL`
   * `total`: `INT NOT NULL`
   * `percentage`: `DECIMAL(5, 2) NOT NULL`

---

## 2. Array Representation Choice

* **`Quiz.questions[]`**: Represented relationally via the `questions.quiz_id` foreign key. There is **no** `questions` JSON column in the `quizzes` table. When fetching a quiz via `get_quiz_by_id(quiz_id)`, the function reconstructs the nested `questions: [...]` list.
* **`Question.options[]`**: Represented natively using MySQL's **`JSON`** data type (`options JSON NOT NULL`), storing the array of choices directly within the question row.

---

## 3. Dynamic LLM Question Flow

There is no pre-built question bank. Questions are created dynamically:
1. **Upload & Extract**: Backend extracts text from PDF/DOCX and calls `create_document(user_id, file_name, file_type, extracted_text)`.
2. **LLM Generation**: AI service generates question dictionaries:
   ```json
   [
     {
       "question": "What is ...?",
       "options": ["Option A", "Option B", "Option C", "Option D"],
       "correct_answer": "Option A",
       "explanation": "Explanation here..."
     }
   ]
   ```
3. **Quiz Persistence**: Backend passes the list to `create_quiz(user_id, document_id, questions)`.
   * **Document Ownership Verification**: Checks that `document_id` belongs to `user_id`. If unauthorized or non-existent, it raises `PermissionError` / `ValueError` and halts.
   * **Transactional Insertion**: Inserts the quiz record and all question records in a single database transaction (`conn.commit()` / `conn.rollback()`).

---

## 4. Security Architecture

### Password Security (`security/password.py`)
* Hashes passwords using `werkzeug.security.generate_password_hash` (scrypt/pbkdf2).
* Plaintext passwords are never stored or logged.
* API responses strictly omit `password_hash`.

### JWT Authentication (`security/auth.py`)
* Provides `register_user()`, `authenticate_user()`, `create_user_token()`, and `get_current_user_id()`.
* Invalid login credentials return a generic `"Invalid email or password."` error to prevent user enumeration.
* Uses `Flask-JWT-Extended` with `JWT_SECRET_KEY` loaded from environment variables.

### Authorization & Ownership (`security/authorization.py`)
* `can_access_document(user_id, document_id)`: Enforces that users only access documents they own.
* `can_access_quiz(user_id, quiz_id)`: Enforces that users only access quizzes they own.
* `can_access_result(user_id, result_id)`: Enforces that users only access test results they own.

### Result Validation (`database/queries.py`)
`create_result(user_id, quiz_id, score, total, percentage)` enforces:
* `score >= 0`
* `total > 0`
* `score <= total`
* `0.0 <= percentage <= 100.0`

### SQL Injection Prevention
* All queries use `%s` parameter markers with tuple bindings.
* No dynamic string formatting (`f"..."` or `+`) is used for SQL statements.

---

## 5. Flask Backend Integration Guide

When the backend teammate builds the Flask app, they must initialize JWT:

```python
from flask import Flask, request, jsonify
from flask_jwt_extended import JWTManager, jwt_required
import os
from dotenv import load_dotenv

from security.auth import register_user, authenticate_user, create_user_token, get_current_user_id
from security.authorization import can_access_quiz, can_access_document, can_access_result
from database.queries import (
    create_document,
    create_quiz,
    get_quiz_by_id,
    get_quizzes_by_user,
    create_result,
    get_results_by_user,
)

load_dotenv()

app = Flask(__name__)
# 1. Initialize JWT Secret & Manager
app.config["JWT_SECRET_KEY"] = os.getenv("JWT_SECRET_KEY", "your-fallback-secret-key-32bytes-min")
jwt = JWTManager(app)

# 2. Auth Routes
@app.route("/api/auth/register", methods=["POST"])
def register():
    data = request.get_json() or {}
    result = register_user(data.get("name"), data.get("email"), data.get("password"))
    if not result["success"]:
        return jsonify({"error": result["error"]}), 400
    token = create_user_token(result["user"]["user_id"])
    return jsonify({"token": token, "user": result["user"]}), 201

@app.route("/api/auth/login", methods=["POST"])
def login():
    data = request.get_json() or {}
    result = authenticate_user(data.get("email"), data.get("password"))
    if not result["success"]:
        return jsonify({"error": result["error"]}), 401
    token = create_user_token(result["user"]["user_id"])
    return jsonify({"token": token, "user": result["user"]}), 200

# 3. Quiz Routes (Calling create_quiz after LLM generation)
@app.route("/api/quizzes", methods=["POST"])
@jwt_required()
def generate_and_save_quiz():
    current_user_id = get_current_user_id()
    data = request.get_json() or {}
    document_id = data.get("document_id")
    generated_questions = data.get("questions") # From LLM service
    
    try:
        quiz_id = create_quiz(current_user_id, document_id, generated_questions)
        return jsonify({"quiz_id": quiz_id}), 201
    except PermissionError as e:
        return jsonify({"error": str(e)}), 403
    except ValueError as e:
        return jsonify({"error": str(e)}), 400

# 4. Protected Quiz Retrieval Route
@app.route("/api/quizzes/<int:quiz_id>", methods=["GET"])
@jwt_required()
def get_quiz(quiz_id):
    current_user_id = get_current_user_id()
    if not can_access_quiz(current_user_id, quiz_id):
        return jsonify({"error": "Forbidden: You do not own this quiz."}), 403
    
    quiz = get_quiz_by_id(quiz_id)
    return jsonify(quiz), 200
```

---

## 6. Testing

### Running Unit Tests (Mocked DB & JWT)
```bash
pytest -v
```
All 31 unit tests run and pass without requiring an active MySQL daemon.

### Testing Live MySQL Connection
To test your local MySQL connection using `.env`:
```bash
python database/test_connection.py
```
Outputs `[SUCCESS]` or `[FAILURE]` safely without exposing credentials.
