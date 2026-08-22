import json
from mysql.connector import Error
from database.connection import get_db_connection


# =======================================================
# USER QUERIES
# =======================================================

def create_user(name: str, email: str, password_hash: str) -> int:
    """
    Inserts a new user record into the users table using parameterized SQL.
    Returns the created user_id.
    """
    conn = get_db_connection()
    if not conn:
        raise ConnectionError("Database connection failed.")
    cursor = None
    try:
        cursor = conn.cursor(dictionary=True)
        query = "INSERT INTO users (name, email, password_hash) VALUES (%s, %s, %s)"
        cursor.execute(query, (name, email, password_hash))
        conn.commit()
        return cursor.lastrowid
    except Error as e:
        conn.rollback()
        raise e
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


def get_user_by_id(user_id: int) -> dict:
    """
    Retrieves a user by user_id using parameterized SQL.
    """
    conn = get_db_connection()
    if not conn:
        raise ConnectionError("Database connection failed.")
    cursor = None
    try:
        cursor = conn.cursor(dictionary=True)
        query = "SELECT user_id, name, email FROM users WHERE user_id = %s"
        cursor.execute(query, (user_id,))
        return cursor.fetchone()
    except Error as e:
        raise e
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


def get_user_by_email(email: str) -> dict:
    """
    Retrieves a user by email address using parameterized SQL.
    """
    conn = get_db_connection()
    if not conn:
        raise ConnectionError("Database connection failed.")
    cursor = None
    try:
        cursor = conn.cursor(dictionary=True)
        query = "SELECT user_id, name, email, password_hash FROM users WHERE email = %s"
        cursor.execute(query, (email,))
        return cursor.fetchone()
    except Error as e:
        raise e
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


# =======================================================
# DOCUMENT QUERIES
# =======================================================

def create_document(user_id: int, file_name: str, file_type: str, extracted_text: str) -> int:
    """
    Inserts an uploaded document record with extracted text.
    Returns the created document_id.
    """
    conn = get_db_connection()
    if not conn:
        raise ConnectionError("Database connection failed.")
    cursor = None
    try:
        cursor = conn.cursor(dictionary=True)
        query = """
            INSERT INTO documents (user_id, file_name, file_type, extracted_text)
            VALUES (%s, %s, %s, %s)
        """
        cursor.execute(query, (user_id, file_name, file_type, extracted_text))
        conn.commit()
        return cursor.lastrowid
    except Error as e:
        conn.rollback()
        raise e
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


def get_document_by_id(document_id: int) -> dict:
    """
    Retrieves a document by its document_id.
    """
    conn = get_db_connection()
    if not conn:
        raise ConnectionError("Database connection failed.")
    cursor = None
    try:
        cursor = conn.cursor(dictionary=True)
        query = "SELECT document_id, user_id, file_name, file_type, extracted_text FROM documents WHERE document_id = %s"
        cursor.execute(query, (document_id,))
        return cursor.fetchone()
    except Error as e:
        raise e
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


def get_documents_by_user(user_id: int) -> list:
    """
    Retrieves all documents uploaded by a specific user.
    """
    conn = get_db_connection()
    if not conn:
        raise ConnectionError("Database connection failed.")
    cursor = None
    try:
        cursor = conn.cursor(dictionary=True)
        query = "SELECT document_id, user_id, file_name, file_type, extracted_text FROM documents WHERE user_id = %s"
        cursor.execute(query, (user_id,))
        return cursor.fetchall()
    except Error as e:
        raise e
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


# =======================================================
# QUIZ QUERIES
# =======================================================

def create_quiz(user_id: int, document_id: int, questions: list = None) -> int:
    """
    MAIN APPLICATION FLOW FOR LLM-GENERATED QUIZZES:
    1. Validates that `document_id` exists and belongs to `user_id`.
    2. Creates the quiz record in `quizzes`.
    3. Inserts each generated question into the `questions` table linked by `quiz_id`.
    4. Commits the transaction atomically.
    
    `questions` format:
    [
        {
            "question": "What is ...?",
            "options": ["Option A", "Option B", "Option C", "Option D"],
            "correct_answer": "Option A",
            "explanation": "Explanation here..."
        },
        ...
    ]
    Returns the created quiz_id.
    Raises PermissionError if document does not belong to user_id.
    Raises ValueError if document does not exist.
    """
    # 1. Document Ownership Validation
    document = get_document_by_id(document_id)
    if not document:
        raise ValueError(f"Document with ID {document_id} does not exist.")
    if int(document["user_id"]) != int(user_id):
        raise PermissionError("Access denied: You do not own this document.")

    conn = get_db_connection()
    if not conn:
        raise ConnectionError("Database connection failed.")
    cursor = None
    try:
        cursor = conn.cursor(dictionary=True)

        # 2. Insert Quiz record
        quiz_query = "INSERT INTO quizzes (user_id, document_id) VALUES (%s, %s)"
        cursor.execute(quiz_query, (user_id, document_id))
        quiz_id = cursor.lastrowid

        # 3. Insert Questions if provided
        if questions:
            question_query = """
                INSERT INTO questions (quiz_id, question, options, correct_answer, explanation)
                VALUES (%s, %s, %s, %s, %s)
            """
            for q in questions:
                options = q.get("options", [])
                options_json = json.dumps(options) if isinstance(options, list) else options
                cursor.execute(
                    question_query,
                    (
                        quiz_id,
                        q.get("question"),
                        options_json,
                        q.get("correct_answer"),
                        q.get("explanation"),
                    ),
                )

        conn.commit()
        return quiz_id
    except Error as e:
        conn.rollback()
        raise e
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


def get_quiz_by_id(quiz_id: int) -> dict:
    """
    Retrieves a quiz and reconstructs its questions:
    {
        "quiz_id": ...,
        "user_id": ...,
        "document_id": ...,
        "questions": [
            {
                "question_id": ...,
                "quiz_id": ...,
                "question": ...,
                "options": [...],
                "correct_answer": ...,
                "explanation": ...
            },
            ...
        ]
    }
    """
    conn = get_db_connection()
    if not conn:
        raise ConnectionError("Database connection failed.")
    cursor = None
    try:
        cursor = conn.cursor(dictionary=True)

        # 1. Fetch Quiz record
        cursor.execute("SELECT quiz_id, user_id, document_id FROM quizzes WHERE quiz_id = %s", (quiz_id,))
        quiz = cursor.fetchone()
        if not quiz:
            return None

        # 2. Fetch Questions belonging to the quiz
        question_query = """
            SELECT question_id, quiz_id, question, options, correct_answer, explanation
            FROM questions
            WHERE quiz_id = %s
            ORDER BY question_id ASC
        """
        cursor.execute(question_query, (quiz_id,))
        questions = cursor.fetchall()
        for q in questions:
            if isinstance(q.get("options"), str):
                try:
                    q["options"] = json.loads(q["options"])
                except Exception:
                    pass

        quiz["questions"] = questions
        return quiz
    except Error as e:
        raise e
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


def get_quizzes_by_user(user_id: int) -> list:
    """
    Retrieves all quizzes created by a user.
    """
    conn = get_db_connection()
    if not conn:
        raise ConnectionError("Database connection failed.")
    cursor = None
    try:
        cursor = conn.cursor(dictionary=True)
        query = "SELECT quiz_id, user_id, document_id FROM quizzes WHERE user_id = %s"
        cursor.execute(query, (user_id,))
        return cursor.fetchall()
    except Error as e:
        raise e
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


def get_quizzes_by_document(document_id: int) -> list:
    """
    Retrieves all quizzes generated from a specific document.
    """
    conn = get_db_connection()
    if not conn:
        raise ConnectionError("Database connection failed.")
    cursor = None
    try:
        cursor = conn.cursor(dictionary=True)
        query = "SELECT quiz_id, user_id, document_id FROM quizzes WHERE document_id = %s"
        cursor.execute(query, (document_id,))
        return cursor.fetchall()
    except Error as e:
        raise e
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


# =======================================================
# QUESTION QUERIES
# =======================================================

def create_question(question: str, options: list, correct_answer: str, explanation: str = None, quiz_id: int = None) -> int:
    """
    STANDALONE / TESTING QUESTION CREATION:
    Note: For regular application workflow with LLM, use `create_quiz()`.
    Inserts a single question record with serialized JSON options.
    Returns the created question_id.
    """
    conn = get_db_connection()
    if not conn:
        raise ConnectionError("Database connection failed.")
    cursor = None
    try:
        cursor = conn.cursor(dictionary=True)
        options_json = json.dumps(options) if isinstance(options, list) else options
        query = """
            INSERT INTO questions (quiz_id, question, options, correct_answer, explanation)
            VALUES (%s, %s, %s, %s, %s)
        """
        cursor.execute(query, (quiz_id, question, options_json, correct_answer, explanation))
        conn.commit()
        return cursor.lastrowid
    except Error as e:
        conn.rollback()
        raise e
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


def get_question_by_id(question_id: int) -> dict:
    """
    Retrieves a single question by question_id.
    """
    conn = get_db_connection()
    if not conn:
        raise ConnectionError("Database connection failed.")
    cursor = None
    try:
        cursor = conn.cursor(dictionary=True)
        query = "SELECT question_id, quiz_id, question, options, correct_answer, explanation FROM questions WHERE question_id = %s"
        cursor.execute(query, (question_id,))
        question_data = cursor.fetchone()
        if question_data and isinstance(question_data.get("options"), str):
            try:
                question_data["options"] = json.loads(question_data["options"])
            except Exception:
                pass
        return question_data
    except Error as e:
        raise e
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


# =======================================================
# RESULT QUERIES
# =======================================================

def create_result(user_id: int, quiz_id: int, score: int, total: int, percentage: float) -> int:
    """
    Inserts a quiz result record with score and percentage.
    
    Validation rules:
    - score must not be negative
    - total must be greater than 0
    - score must not be greater than total
    - percentage must be between 0 and 100
    
    Returns the created result_id.
    Raises ValueError on validation failure.
    """
    if score is None or total is None or percentage is None:
        raise ValueError("score, total, and percentage are required.")
    if total <= 0:
        raise ValueError("Total questions must be greater than 0.")
    if score < 0:
        raise ValueError("Score cannot be negative.")
    if score > total:
        raise ValueError("Score cannot be greater than total questions.")
    if percentage < 0.0 or percentage > 100.0:
        raise ValueError("Percentage must be between 0 and 100.")

    conn = get_db_connection()
    if not conn:
        raise ConnectionError("Database connection failed.")
    cursor = None
    try:
        cursor = conn.cursor(dictionary=True)
        query = """
            INSERT INTO results (user_id, quiz_id, score, total, percentage)
            VALUES (%s, %s, %s, %s, %s)
        """
        cursor.execute(query, (user_id, quiz_id, score, total, float(percentage)))
        conn.commit()
        return cursor.lastrowid
    except Error as e:
        conn.rollback()
        raise e
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


def get_result_by_id(result_id: int) -> dict:
    """
    Retrieves a result by result_id.
    """
    conn = get_db_connection()
    if not conn:
        raise ConnectionError("Database connection failed.")
    cursor = None
    try:
        cursor = conn.cursor(dictionary=True)
        query = "SELECT result_id, user_id, quiz_id, score, total, percentage FROM results WHERE result_id = %s"
        cursor.execute(query, (result_id,))
        return cursor.fetchone()
    except Error as e:
        raise e
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


def get_results_by_user(user_id: int) -> list:
    """
    Retrieves all quiz results for a specific user.
    """
    conn = get_db_connection()
    if not conn:
        raise ConnectionError("Database connection failed.")
    cursor = None
    try:
        cursor = conn.cursor(dictionary=True)
        query = "SELECT result_id, user_id, quiz_id, score, total, percentage FROM results WHERE user_id = %s"
        cursor.execute(query, (user_id,))
        return cursor.fetchall()
    except Error as e:
        raise e
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


def get_results_by_quiz(quiz_id: int) -> list:
    """
    Retrieves all results for a specific quiz.
    """
    conn = get_db_connection()
    if not conn:
        raise ConnectionError("Database connection failed.")
    cursor = None
    try:
        cursor = conn.cursor(dictionary=True)
        query = "SELECT result_id, user_id, quiz_id, score, total, percentage FROM results WHERE quiz_id = %s"
        cursor.execute(query, (quiz_id,))
        return cursor.fetchall()
    except Error as e:
        raise e
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()
