import pandas as pd
from utils.db import get_db_connection
from .sql_validator import SQLValidator

class SQLExecutor:
    def __init__(self):
        self.validator = SQLValidator()

    def run_query(self, sql_query):
        """Validates and executes the SQL query, returning a Pandas DataFrame."""
        # 1. Auto-fix
        fixed_query = self.validator.auto_fix(sql_query)
        
        # 2. Handle multi-statement slip-ups (take first valid SELECT)
        if ';' in fixed_query:
            statements = [s.strip() for s in fixed_query.split(';') if s.strip()]
            if len(statements) > 1:
                # Prioritize statements that start with SELECT
                select_statements = [s for s in statements if s.upper().startswith('SELECT')]
                fixed_query = select_statements[0] if select_statements else statements[0]
                fixed_query += ';' # Re-add semicolon for the single statement
        
        # 2. Validate
        is_safe, message = self.validator.is_safe(fixed_query)
        if not is_safe:
            raise ValueError(f"SQL Validation Error: {message}")
            
        # 3. Execute
        conn = get_db_connection()
        try:
            df = pd.read_sql_query(fixed_query, conn)
            return df, fixed_query
        except Exception as e:
            raise Exception(f"Database Execution Error: {str(e)}")
        finally:
            conn.close()
