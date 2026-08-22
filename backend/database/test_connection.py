import os
import sys

# Ensure repository root is on sys.path regardless of working directory
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from database.connection import get_db_connection


def check_mysql_connection():
    """
    Safely tests the live MySQL database connection using configuration from .env.
    Never exposes passwords or sensitive credentials in stdout.
    """
    print("=" * 60)
    print("Testing MySQL Database Connection...")
    print("=" * 60)
    
    try:
        connection = get_db_connection()
        if connection is not None and connection.is_connected():
            db_info = connection.get_server_info()
            db_name = connection.database
            print("[SUCCESS] MySQL Connection Successful!")
            print(f"Connected to Database: {db_name}")
            print(f"MySQL Server Version:  {db_info}")
            connection.close()
            print("Connection closed cleanly.")
            return True
        else:
            print("[FAILURE] MySQL Connection Failed.")
            print("Please verify that your MySQL server is running and your .env configuration is correct.")
            return False
    except Exception as e:
        print("[FAILURE] MySQL Connection Failed.")
        print(f"Error details: {e}")
        return False


if __name__ == "__main__":
    success = check_mysql_connection()
    sys.exit(0 if success else 1)
