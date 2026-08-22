import os
import sys
from datetime import timedelta
from flask import Flask, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from dotenv import load_dotenv

# Add the backend directory and workspace root to Python path so database
# and security modules resolve correctly when running app.py
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Load environment variables
load_dotenv()

from database.connection import get_db_connection
from routes.auth import auth_bp

app = Flask(__name__)

# Configure Flask-JWT-Extended
app.config["JWT_SECRET_KEY"] = os.getenv("JWT_SECRET_KEY", "dev_jwt_secret_key_987654321")
try:
    token_hours = int(os.getenv("JWT_ACCESS_TOKEN_EXPIRES_HOURS", "24"))
except ValueError:
    token_hours = 24
app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(hours=token_hours)

jwt = JWTManager(app)

# Custom JWT loaders to format authorization errors to match our JSON contract
@jwt.expired_token_loader
def expired_token_callback(jwt_header, jwt_payload):
    return jsonify({
        "error": "UNAUTHORIZED",
        "message": "Token has expired"
    }), 401

@jwt.invalid_token_loader
def invalid_token_callback(error):
    return jsonify({
        "error": "UNAUTHORIZED",
        "message": "Invalid token"
    }), 401

@jwt.unauthorized_loader
def missing_token_callback(error):
    return jsonify({
        "error": "UNAUTHORIZED",
        "message": "Authentication token is missing"
    }), 401

# Configure CORS
allowed_origins_env = os.getenv("CORS_ALLOWED_ORIGINS", "http://localhost:3000,http://localhost:5173")
origins = [origin.strip() for origin in allowed_origins_env.split(",") if origin.strip()]

CORS(app, resources={r"/api/*": {"origins": origins}})

# Register blueprints
app.register_blueprint(auth_bp, url_prefix='/api')

# Test database connection at startup
conn = get_db_connection()
if conn:
    print("Database Connection: OK (Connected to SQL Database)")
    try:
        conn.close()
    except Exception:
        pass
else:
    print("Database Connection: WARNING (Could not connect to SQL Database. Please ensure MySQL is running.)", file=sys.stderr)

# Global Error Handlers
@app.errorhandler(404)
def not_found_error(error):
    return jsonify({
        "error": "NOT_FOUND",
        "message": "The requested resource could not be found"
    }), 404

@app.errorhandler(400)
def bad_request_error(error):
    return jsonify({
        "error": "BAD_REQUEST",
        "message": "The server could not understand the request due to invalid syntax or format"
    }), 400

@app.errorhandler(500)
def internal_server_error(error):
    return jsonify({
        "error": "SERVER_ERROR",
        "message": "An unexpected internal server error occurred"
    }), 500

if __name__ == '__main__':
    port = int(os.getenv("PORT", 5000))
    app.run(host='0.0.0.0', port=port, debug=True)
