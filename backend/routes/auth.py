from flask import Blueprint, request, jsonify, g
from backend.services.auth_service import (
    register_user,
    login_user,
    ValidationError,
    DuplicateUserError,
    InvalidCredentialsError
)
from backend.middleware.auth_middleware import token_required

# Define Blueprint registered with '/api' in main app
auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint to verify backend status."""
    return jsonify({"status": "ok"}), 200

@auth_bp.route('/auth/register', methods=['POST'])
def register():
    """Endpoint for user registration."""
    data = request.get_json(silent=True)
    if data is None:
        return jsonify({
            "error": "INVALID_REQUEST",
            "message": "Request body must be a valid JSON object"
        }), 400
        
    name = data.get("name")
    email = data.get("email")
    password = data.get("password")
    
    try:
        response_data = register_user(name, email, password)
        return jsonify(response_data), 201
    except ValidationError as e:
        return jsonify({
            "error": "VALIDATION_ERROR",
            "message": str(e)
        }), 400
    except DuplicateUserError as e:
        return jsonify({
            "error": "DUPLICATE_EMAIL",
            "message": str(e)
        }), 409
    except Exception as e:
        # Avoid leaking internal stack trace/database error
        return jsonify({
            "error": "SERVER_ERROR",
            "message": "An unexpected error occurred during registration"
        }), 500

@auth_bp.route('/auth/login', methods=['POST'])
def login():
    """Endpoint for user login."""
    data = request.get_json(silent=True)
    if data is None:
        return jsonify({
            "error": "INVALID_REQUEST",
            "message": "Request body must be a valid JSON object"
        }), 400
        
    email = data.get("email")
    password = data.get("password")
    
    try:
        response_data = login_user(email, password)
        return jsonify(response_data), 200
    except ValidationError as e:
        return jsonify({
            "error": "VALIDATION_ERROR",
            "message": str(e)
        }), 400
    except InvalidCredentialsError as e:
        return jsonify({
            "error": "INVALID_CREDENTIALS",
            "message": str(e)
        }), 401
    except Exception as e:
        return jsonify({
            "error": "SERVER_ERROR",
            "message": "An unexpected error occurred during login"
        }), 500

@auth_bp.route('/auth/me', methods=['GET'])
@token_required
def get_me():
    """Endpoint to retrieve authenticated current user."""
    return jsonify(g.current_user), 200
