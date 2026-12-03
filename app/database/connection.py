import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "serviceflow.db"

def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.execute("PRAGMA foreign_keys = ON")
    return connection
