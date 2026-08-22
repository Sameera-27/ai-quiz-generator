from flask import Blueprint, request, jsonify
from security.auth import register_user, authenticate_user, create_user_token
from database.queries import get_user_by_id
from flask_jwt_extended import jwt_required, get_jwt_identity

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint to verify backend status."""
    return jsonify({
        "success": True,
        "message": "API is running"
    }), 200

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
    
    if not name or not email or not password:
        return jsonify({
            "error": "VALIDATION_ERROR",
            "message": "Name, email and password are required"
        }), 400
        
    res = register_user(name, email, password)
    if not res.get("success"):
        error_msg = res.get("error", "Registration failed")
        if "already registered" in error_msg.lower():
            return jsonify({
                "error": "DUPLICATE_EMAIL",
                "message": error_msg
            }), 409
        return jsonify({
            "error": "VALIDATION_ERROR",
            "message": error_msg
        }), 400
        
    user = res["user"]
    user_id = user["user_id"]
    token = create_user_token(user_id)
    
    # Map back to the expected API contract
    return jsonify({
        "user": {
            "id": f"user_{user_id}",
            "name": user["name"],
            "email": user["email"]
        },
        "token": token
    }), 201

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
    
    if not email or not password:
        return jsonify({
            "error": "VALIDATION_ERROR",
            "message": "Email and password are required"
        }), 400
        
    res = authenticate_user(email, password)
    if not res.get("success"):
        return jsonify({
            "error": "INVALID_CREDENTIALS",
            "message": res.get("error", "Invalid email or password")
        }), 401
        
    user = res["user"]
    user_id = user["user_id"]
    token = create_user_token(user_id)
    
    # Map back to the expected API contract
    return jsonify({
        "user": {
            "id": f"user_{user_id}",
            "name": user["name"],
            "email": user["email"]
        },
        "token": token
    }), 200

@auth_bp.route('/auth/me', methods=['GET'])
@jwt_required()
def get_me():
    """Endpoint to retrieve authenticated current user."""
    identity = get_jwt_identity()
    if identity is None:
        return jsonify({
            "error": "UNAUTHORIZED",
            "message": "Invalid token"
        }), 401
        
    try:
        user_id = int(identity)
    except (ValueError, TypeError):
        return jsonify({
            "error": "UNAUTHORIZED",
            "message": "Invalid token identity"
        }), 401
        
    user = get_user_by_id(user_id)
    if not user:
        return jsonify({
            "error": "UNAUTHORIZED",
            "message": "User not found"
        }), 401
        
    # Map to the expected API contract
    return jsonify({
        "id": f"user_{user['user_id']}",
        "name": user["name"],
        "email": user["email"]
    }), 200
