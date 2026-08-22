from functools import wraps
from flask import request, jsonify, g
from backend.services.auth_service import decode_token, get_user_by_id, ValidationError

def token_required(f):
    """Decorator to enforce JWT authentication on endpoints."""
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        
        # Check for Authorization header
        if 'Authorization' in request.headers:
            auth_header = request.headers['Authorization']
            parts = auth_header.split()
            if len(parts) == 2 and parts[0].lower() == 'bearer':
                token = parts[1]
                
        if not token:
            return jsonify({
                "error": "UNAUTHORIZED",
                "message": "Authentication token is missing"
            }), 401
            
        try:
            payload = decode_token(token)
            user_id = payload.get("sub")
            if not user_id:
                return jsonify({
                    "error": "UNAUTHORIZED",
                    "message": "Token is invalid"
                }), 401
                
            user = get_user_by_id(user_id)
            if not user:
                return jsonify({
                    "error": "UNAUTHORIZED",
                    "message": "User not found"
                }), 401
                
            # Attach the user info to the request globals
            g.current_user = user
            
        except ValidationError as e:
            return jsonify({
                "error": "UNAUTHORIZED",
                "message": str(e)
            }), 401
        except Exception:
            return jsonify({
                "error": "UNAUTHORIZED",
                "message": "Authentication failed"
            }), 401
            
        return f(*args, **kwargs)
    return decorated
