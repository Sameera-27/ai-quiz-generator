import os
from flask_jwt_extended import create_access_token, get_jwt_identity
from dotenv import load_dotenv
from database.queries import create_user, get_user_by_email
from security.password import hash_password, verify_password

# Load environment configuration
load_dotenv()
JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY")


def register_user(name: str, email: str, password: str) -> dict:
    """
    Registers a new user:
    1. Validates required input fields.
    2. Checks if email is already registered.
    3. Hashes the plaintext password securely.
    4. Persists the user in the database using create_user().
    5. Returns safe user information (never exposing the password hash).
    """
    # 1. Validate required fields
    if not name or not name.strip():
        return {"success": False, "error": "Name is required."}
    if not email or not email.strip():
        return {"success": False, "error": "Email is required."}
    if not password or not password.strip():
        return {"success": False, "error": "Password is required."}

    clean_name = name.strip()
    clean_email = email.strip().lower()

    # 2. Check if email already exists
    existing_user = get_user_by_email(clean_email)
    if existing_user:
        return {"success": False, "error": "Email is already registered."}

    # 3. Hash the password (never store plaintext)
    password_hash = hash_password(password)

    # 4. Store user in database
    user_id = create_user(
        name=clean_name,
        email=clean_email,
        password_hash=password_hash,
    )

    # 5. Return safe user dictionary (without password_hash)
    return {
        "success": True,
        "user": {
            "user_id": user_id,
            "name": clean_name,
            "email": clean_email,
        },
    }


def authenticate_user(email: str, password: str) -> dict:
    """
    Authenticates user credentials:
    1. Looks up the user by email.
    2. Verifies the password against the stored hash.
    3. Rejects invalid credentials safely without revealing if the email exists.
    4. Returns safe user information when valid.
    """
    # Validate non-empty credentials
    if not email or not email.strip() or not password:
        return {"success": False, "error": "Invalid email or password."}

    clean_email = email.strip().lower()

    # 1. Find user by email
    user = get_user_by_email(clean_email)
    if not user:
        # Generic error message: does NOT reveal if email exists
        return {"success": False, "error": "Invalid email or password."}

    # 2. Verify password
    if not verify_password(password, user["password_hash"]):
        # Same generic error message for incorrect password
        return {"success": False, "error": "Invalid email or password."}

    # 3. Return safe user information (never password_hash)
    return {
        "success": True,
        "user": {
            "user_id": user["user_id"],
            "name": user["name"],
            "email": user["email"],
        },
    }


def create_user_token(user_id: int) -> str:
    """
    Generates a signed JWT access token for the authenticated user_id
    using Flask-JWT-Extended.
    """
    return create_access_token(identity=str(user_id))


def get_current_user_id() -> int:
    """
    Extracts the authenticated user_id from the current request's JWT token.
    Returns integer user_id if valid, or None if not present.
    """
    identity = get_jwt_identity()
    if identity is not None:
        try:
            return int(identity)
        except (ValueError, TypeError):
            return None
    return None
