import os
import re
import uuid
import datetime
import bcrypt
import jwt
from backend.utils.db import get_users_collection

# Compile regex for email validation
EMAIL_REGEX = re.compile(r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$")

# Load configuration from environment
JWT_SECRET = os.getenv("JWT_SECRET", "dev_jwt_secret_key_987654321")
try:
    JWT_EXPIRES_IN = int(os.getenv("JWT_EXPIRES_IN", "86400"))
except ValueError:
    JWT_EXPIRES_IN = 86400


class AuthError(Exception):
    """Base exception for authentication service."""
    pass


class ValidationError(AuthError):
    """Exception raised for input validation errors."""
    pass


class DuplicateUserError(AuthError):
    """Exception raised when an email is already registered."""
    pass


class InvalidCredentialsError(AuthError):
    """Exception raised for invalid login credentials."""
    pass


def validate_registration_inputs(name, email, password):
    """Validates registration input presence and formats."""
    if not name or not isinstance(name, str) or not name.strip():
        raise ValidationError("Name is required and must be a string")
    if not email or not isinstance(email, str) or not email.strip():
        raise ValidationError("Email is required and must be a string")
    if not password or not isinstance(password, str) or not password.strip():
        raise ValidationError("Password is required and must be a string")
    
    # Check email format
    if not EMAIL_REGEX.match(email.strip()):
        raise ValidationError("Invalid email format")
    
    # Check password strength (minimum length check)
    if len(password) < 6:
        raise ValidationError("Password must be at least 6 characters long")


def generate_token(user_id: str) -> str:
    """Generates a secure JWT token for the user."""
    payload = {
        "sub": user_id,
        "iat": datetime.datetime.utcnow(),
        "exp": datetime.datetime.utcnow() + datetime.timedelta(seconds=JWT_EXPIRES_IN)
    }
    return jwt.encode(payload, JWT_SECRET, algorithm="HS256")


def decode_token(token: str) -> dict:
    """Decodes and validates a JWT token."""
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
        return payload
    except jwt.ExpiredSignatureError:
        raise ValidationError("Token has expired")
    except jwt.InvalidTokenError:
        raise ValidationError("Invalid token")


def register_user(name, email, password) -> dict:
    """Registers a new user and returns user info + JWT token."""
    # 1. Validate inputs
    validate_registration_inputs(name, email, password)
    
    users = get_users_collection()
    normalized_email = email.lower().strip()
    
    # 2. Check for duplicate email
    if users.find_one({"email": normalized_email}):
        raise DuplicateUserError("Email address is already registered")
    
    # 3. Hash the password securely
    salt = bcrypt.gensalt()
    hashed_password = bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')
    
    # 4. Generate user ID and save user to DB
    user_id = f"user_{uuid.uuid4().hex[:12]}"
    user_doc = {
        "_id": user_id,
        "name": name.strip(),
        "email": normalized_email,
        "password_hash": hashed_password,
        "created_at": datetime.datetime.utcnow().isoformat()
    }
    users.insert_one(user_doc)
    
    # 5. Generate token and return
    token = generate_token(user_id)
    return {
        "user": {
            "id": user_id,
            "name": user_doc["name"],
            "email": user_doc["email"]
        },
        "token": token
    }


def login_user(email, password) -> dict:
    """Authenticates a user and returns user info + JWT token."""
    if not email or not password:
        raise ValidationError("Email and password are required")
        
    users = get_users_collection()
    normalized_email = email.lower().strip()
    
    # Find user
    user_doc = users.find_one({"email": normalized_email})
    if not user_doc:
        raise InvalidCredentialsError("Invalid email or password")
        
    # Verify password hash
    if not bcrypt.checkpw(password.encode('utf-8'), user_doc["password_hash"].encode('utf-8')):
        raise InvalidCredentialsError("Invalid email or password")
        
    # Generate token
    token = generate_token(user_doc["_id"])
    return {
        "user": {
            "id": user_doc["_id"],
            "name": user_doc["name"],
            "email": user_doc["email"]
        },
        "token": token
    }


def get_user_by_id(user_id: str) -> dict:
    """Retrieves a user profile by ID safely without password hash."""
    users = get_users_collection()
    user_doc = users.find_one({"_id": user_id})
    if not user_doc:
        return None
    return {
        "id": user_doc["_id"],
        "name": user_doc["name"],
        "email": user_doc["email"]
    }
