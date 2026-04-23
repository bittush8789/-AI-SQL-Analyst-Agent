import os
import sqlite3
import psycopg2
from psycopg2 import pool
from dotenv import load_dotenv
import logging

load_dotenv()
logger = logging.getLogger('db')

# Config
DB_TYPE = os.getenv('DB_TYPE', 'sqlite') # 'sqlite' or 'postgres'
DB_PATH = os.getenv('DB_PATH', 'database/company.db')

# Postgres Config
POSTGRES_HOST = os.getenv('POSTGRES_HOST', 'localhost')
POSTGRES_PORT = os.getenv('POSTGRES_PORT', '5432')
POSTGRES_DB = os.getenv('POSTGRES_DB', 'ai_analyst')
POSTGRES_USER = os.getenv('POSTGRES_USER', 'postgres')
POSTGRES_PASSWORD = os.getenv('POSTGRES_PASSWORD', 'postgres')

# Global Pool for Postgres
pg_pool = None

def init_postgres_pool():
    global pg_pool
    if DB_TYPE == 'postgres' and pg_pool is None:
        try:
            pg_pool = psycopg2.pool.SimpleConnectionPool(
                1, 20,
                user=POSTGRES_USER,
                password=POSTGRES_PASSWORD,
                host=POSTGRES_HOST,
                port=POSTGRES_PORT,
                database=POSTGRES_DB
            )
            logger.info("PostgreSQL Connection Pool initialized.")
        except Exception as e:
            logger.error(f"Failed to initialize PostgreSQL Pool: {e}")
            raise e

def get_db_connection():
    """Returns a connection based on the configured DB_TYPE."""
    if DB_TYPE == 'postgres':
        if pg_pool is None:
            init_postgres_pool()
        return pg_pool.getconn()
    else:
        # SQLite
        db_dir = os.path.dirname(DB_PATH)
        if db_dir and not os.path.exists(db_dir):
            os.makedirs(db_dir)
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        return conn

def release_db_connection(conn):
    if DB_TYPE == 'postgres' and pg_pool:
        pg_pool.putconn(conn)
    else:
        conn.close()

def execute_query(query, params=None):
    """Executes a SQL query and returns the results."""
    conn = get_db_connection()
    try:
        if DB_TYPE == 'postgres':
            cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        else:
            cursor = conn.cursor()
            
        cursor.execute(query, params or ())
        
        if query.strip().upper().startswith('SELECT') or query.strip().upper().startswith('WITH'):
            if DB_TYPE == 'postgres':
                results = [dict(row) for row in cursor.fetchall()]
            else:
                results = [dict(row) for row in cursor.fetchall()]
            return results
        else:
            conn.commit()
            return cursor.rowcount
    finally:
        release_db_connection(conn)
