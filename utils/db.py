import sqlite3
import pandas as pd
import os
from sqlalchemy import create_engine
from utils.logger import logger

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'database', 'company.db')

def get_db_connection():
    try:
        conn = sqlite3.connect(DB_PATH)
        return conn
    except Exception as e:
        logger.error(f"Error connecting to database: {e}")
        return None

def execute_query(query):
    conn = get_db_connection()
    if conn is None:
        return None, "Database connection failed"
    
    try:
        df = pd.read_sql_query(query, conn)
        conn.close()
        return df, None
    except Exception as e:
        conn.close()
        return None, str(e)

def get_schema_info():
    conn = get_db_connection()
    if conn is None:
        return ""
    
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = cursor.fetchall()
    
    schema_str = ""
    for table in tables:
        table_name = table[0]
        schema_str += f"\nTable: {table_name}\nColumns:\n"
        cursor.execute(f"PRAGMA table_info({table_name})")
        columns = cursor.fetchall()
        for col in columns:
            schema_str += f" - {col[1]} ({col[2]})\n"
            
    conn.close()
    return schema_str

def get_engine():
    return create_engine(f"sqlite:///{DB_PATH}")
