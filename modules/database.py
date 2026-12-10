import sqlite3
from pathlib import Path

# Locate the project root directory
PROJECT_DIR = Path(__file__).resolve().parent.parent

# Database file path
DB_PATH = PROJECT_DIR / "database" / "mineral_assistant.db"


def get_connection():
    """Create and return a database connection."""
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection