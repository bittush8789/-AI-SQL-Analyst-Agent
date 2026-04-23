import os
from .db import get_db_connection, release_db_connection, DB_TYPE

def get_database_schema():
    """Reads the database schema and returns it as a formatted string."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        
        if DB_TYPE == 'postgres':
            # Get all table names for PostgreSQL
            cursor.execute("""
                SELECT table_name 
                FROM information_schema.tables 
                WHERE table_schema = 'public'
            """)
            tables = [row[0] if isinstance(row, tuple) else row['table_name'] for row in cursor.fetchall()]
            
            schema_info = []
            for table in tables:
                cursor.execute(f"""
                    SELECT column_name, data_type 
                    FROM information_schema.columns 
                    WHERE table_name = '{table}'
                """)
                columns = cursor.fetchall()
                col_details = [f"{c[0]} ({c[1]})" if isinstance(c, tuple) else f"{c['column_name']} ({c['data_type']})" for c in columns]
                schema_info.append(f"Table: {table}\nColumns: {', '.join(col_details)}")
        else:
            # SQLite
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
            tables = [row[0] if isinstance(row, tuple) else row['name'] for row in cursor.fetchall() if not (row[0] if isinstance(row, tuple) else row['name']).startswith('sqlite_')]
            
            schema_info = []
            for table in tables:
                cursor.execute(f"PRAGMA table_info({table});")
                columns = cursor.fetchall()
                col_details = [f"{col[1]} ({col[2]})" if isinstance(col, tuple) else f"{col['name']} ({col['type']})" for col in columns]
                schema_info.append(f"Table: {table}\nColumns: {', '.join(col_details)}")
            
        return "\n\n".join(schema_info)
    except Exception as e:
        return f"Error reading schema: {str(e)}"
    finally:
        release_db_connection(conn)

def get_table_names():
    """Returns a list of table names in the database."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        if DB_TYPE == 'postgres':
            cursor.execute("SELECT table_name FROM information_schema.tables WHERE table_schema = 'public'")
            return [row[0] if isinstance(row, tuple) else row['table_name'] for row in cursor.fetchall()]
        else:
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
            return [row[0] if isinstance(row, tuple) else row['name'] for row in cursor.fetchall() if not (row[0] if isinstance(row, tuple) else row['name']).startswith('sqlite_')]
    finally:
        release_db_connection(conn)
