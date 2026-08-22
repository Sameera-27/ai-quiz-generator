import os
import sys
from flask import Flask, jsonify
from flask_cors import CORS
from dotenv import load_dotenv

# Add the workspace root to Python path so relative imports work correctly
# if app.py is executed directly from inside the backend directory.
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Load environment variables
load_dotenv()

from backend.utils.db import test_connection
from backend.routes.auth import auth_bp

app = Flask(__name__)

# Configure CORS
# We read origins from the environment or default to common local frontend development ports
allowed_origins_env = os.getenv("CORS_ALLOWED_ORIGINS", "http://localhost:3000,http://localhost:5173")
origins = [origin.strip() for origin in allowed_origins_env.split(",") if origin.strip()]

CORS(app, resources={r"/api/*": {"origins": origins}})

# Register blueprints
app.register_blueprint(auth_bp, url_prefix='/api')

# Test database connection at startup
if test_connection():
    print("Database Connection: OK (Connected to MongoDB)")
else:
    print("Database Connection: WARNING (Could not connect to MongoDB. Please ensure MongoDB is running.)", file=sys.stderr)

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
    # Run server on all interfaces for ease of testing
    app.run(host='0.0.0.0', port=port, debug=True)
