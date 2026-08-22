from werkzeug.security import generate_password_hash, check_password_hash


def hash_password(plain_password: str) -> str:
    """
    Hashes a plain-text password using Werkzeug security.
    Uses secure modern hashing (scrypt / pbkdf2).
    """
    if not plain_password or not isinstance(plain_password, str):
        raise ValueError("Password must be a non-empty string.")
    return generate_password_hash(plain_password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verifies a plain-text password against the stored password hash.
    Returns True if valid, False otherwise.
    """
    if not plain_password or not hashed_password:
        return False
    return check_password_hash(hashed_password, plain_password)
