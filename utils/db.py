import sqlite3
import os
from dotenv import load_dotenv

load_dotenv()

DB_PATH = os.getenv('DB_PATH', 'database/company.db')

def get_db_connection():
    """Establishes and returns a connection to the SQLite database."""
    # Ensure the directory exists
    db_dir = os.path.dirname(DB_PATH)
    if db_dir and not os.path.exists(db_dir):
        os.makedirs(db_dir)
        
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def execute_query(query, params=None):
    """Executes a SQL query and returns the results as a list of dictionaries."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        if params:
            cursor.execute(query, params)
        else:
            cursor.execute(query)
        
        if query.strip().upper().startswith('SELECT') or query.strip().upper().startswith('WITH'):
            results = [dict(row) for row in cursor.fetchall()]
            return results
        else:
            conn.commit()
            return cursor.rowcount
    finally:
        conn.close()
