from utils.db import execute_query
from utils.logger import logger
from agents.sql_validator import SQLValidator

class SQLExecutor:
    def __init__(self, groq_client):
        self.groq = groq_client
        self.validator = SQLValidator()

    def execute(self, sql, question=None):
        # Validate
        is_safe, error_msg = self.validator.validate(sql)
        if not is_safe:
            return None, f"Validation Error: {error_msg}"

        # Execute
        df, error = execute_query(sql)
        
        # If error, try to fix once
        if error and self.groq:
            logger.info(f"Query failed, attempting auto-fix for: {sql}")
            fixed_sql = self._auto_fix(sql, error, question)
            if fixed_sql:
                is_safe, error_msg = self.validator.validate(fixed_sql)
                if is_safe:
                    df, error = execute_query(fixed_sql)
                    if not error:
                        return df, None, fixed_sql
        
        return df, error, sql

    def _auto_fix(self, sql, error, question):
        prompt = f"""
        The following SQL query failed with an error in SQLite:
        QUERY: {sql}
        ERROR: {error}
        ORIGINAL QUESTION: {question}
        
        Please provide the corrected SQL query. Return ONLY the SQL.
        """
        fixed_sql = self.groq.get_completion(prompt)
        if fixed_sql:
            fixed_sql = fixed_sql.replace('```sql', '').replace('```', '').strip()
        return fixed_sql
