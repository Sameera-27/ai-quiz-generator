import os
import sys
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, ConfigurationError
from dotenv import load_dotenv

# Ensure env variables are loaded
load_dotenv()

MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017/ai_quiz_generator")

class MockCollection:
    """In-memory mock for PyMongo Collection."""
    def __init__(self, name):
        self.name = name
        self.data = {}

    def find_one(self, filter_dict):
        for doc in self.data.values():
            match = True
            for k, v in filter_dict.items():
                if doc.get(k) != v:
                    match = False
                    break
            if match:
                return doc.copy()
        return None

    def insert_one(self, document):
        doc_id = document.get("_id")
        if not doc_id:
            import uuid
            doc_id = f"user_{uuid.uuid4().hex[:12]}"
            document["_id"] = doc_id
        self.data[doc_id] = document.copy()
        
        # Return a simple mock result object
        class InsertOneResult:
            def __init__(self, inserted_id):
                self.inserted_id = inserted_id
        return InsertOneResult(doc_id)

class MockDatabase:
    """In-memory mock for PyMongo Database."""
    def __init__(self):
        self.collections = {}

    def __getitem__(self, name):
        if name not in self.collections:
            self.collections[name] = MockCollection(name)
        return self.collections[name]

# Initialize connection or fallback
db = None
is_mock = False

try:
    # Set serverSelectionTimeoutMS low so we fail fast to mock
    client = MongoClient(MONGODB_URI, serverSelectionTimeoutMS=1500)
    client.admin.command('ping')
    try:
        db = client.get_default_database()
    except ConfigurationError:
        db = client['ai_quiz_generator']
    is_mock = False
except Exception as e:
    print(f"MongoDB connection failed: {e}", file=sys.stderr)
    print("WARNING: Falling back to IN-MEMORY Mock Database for development/testing.", file=sys.stderr)
    db = MockDatabase()
    is_mock = True

def get_db():
    """Returns the PyMongo Database instance (or mock)."""
    return db

def get_users_collection():
    """Returns the PyMongo Collection instance for users (or mock)."""
    return db['users']

def test_connection():
    """Pings the database to ensure connection is active."""
    if is_mock:
        return False
    try:
        client.admin.command('ping')
        return True
    except ConnectionFailure:
        return False
