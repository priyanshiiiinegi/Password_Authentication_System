import sqlite3
import os

# Get the project directory
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Create database folder if it doesn't exist
DATABASE_FOLDER = os.path.join(BASE_DIR, "database")
os.makedirs(DATABASE_FOLDER, exist_ok=True)

# Database file location
DB_PATH = os.path.join(
    DATABASE_FOLDER,
    "authentication.db"
)


# Function to connect to database
def get_connection():

    connection = sqlite3.connect(DB_PATH)

    return connection


# Function to create database table
def create_tables(verbose=False):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            username TEXT UNIQUE NOT NULL,

            password_hash TEXT NOT NULL,

            salt TEXT NOT NULL,

            failed_attempts INTEGER DEFAULT 0,

            is_locked INTEGER DEFAULT 0,

            locked_until REAL DEFAULT 0,

            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Migration: add locked_until to databases created by the old version
    cursor.execute("PRAGMA table_info(users)")
    columns = [row[1] for row in cursor.fetchall()]

    if "locked_until" not in columns:
        cursor.execute(
            "ALTER TABLE users ADD COLUMN locked_until REAL DEFAULT 0"
        )

    connection.commit()
    connection.close()

    if verbose:
        print("Database created successfully!")
        print("Users table created successfully!")


# Execute when this file is run directly
if __name__ == "__main__":

    create_tables(verbose=True)