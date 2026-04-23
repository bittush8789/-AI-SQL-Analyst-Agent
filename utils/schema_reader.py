import sqlite3
import os
from .db import get_db_connection

def get_database_schema():
    """Reads the database schema and returns it as a formatted string."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        
        # Get all table names
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = [row['name'] for row in cursor.fetchall() if not row['name'].startswith('sqlite_')]
        
        schema_info = []
        for table in tables:
            cursor.execute(f"PRAGMA table_info({table});")
            columns = cursor.fetchall()
            col_details = [f"{col['name']} ({col['type']})" for col in columns]
            schema_info.append(f"Table: {table}\nColumns: {', '.join(col_details)}")
            
        return "\n\n".join(schema_info)
    except Exception as e:
        return f"Error reading schema: {str(e)}"
    finally:
        conn.close()

def get_table_names():
    """Returns a list of table names in the database."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        return [row['name'] for row in cursor.fetchall() if not row['name'].startswith('sqlite_')]
    finally:
        conn.close()
