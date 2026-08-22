import os
import mysql.connector
from mysql.connector import Error
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


def get_db_connection():
    """
    Reads MySQL configuration from environment variables, connects to the database,
    and returns the active MySQL connection object.
    
    Catches connection errors safely without exposing sensitive credentials.
    """
    # 1. Read MySQL configuration from environment variables
    host = os.getenv("MYSQL_HOST", "localhost")
    port = int(os.getenv("MYSQL_PORT", 3306))
    user = os.getenv("MYSQL_USER", "root")
    password = os.getenv("MYSQL_PASSWORD", "")
    database = os.getenv("MYSQL_DATABASE", "ai_quiz_generator")

    # 2. Establish connection to MySQL
    try:
        connection = mysql.connector.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database=database,
        )
        return connection
    except Error as err:
        # 3. Handle connection errors safely without exposing credentials
        print(f"[Database Error] Failed to connect to MySQL: {err.msg} (Error Code: {err.errno})")
        return None
