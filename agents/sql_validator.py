import re

class SQLValidator:
    def __init__(self):
        self.forbidden_keywords = [
            'DROP', 'DELETE', 'UPDATE', 'INSERT', 'ALTER', 'TRUNCATE', 
            'PRAGMA', 'GRANT', 'REVOKE', 'EXEC', 'EXECUTE', 'CREATE'
        ]
        self.allowed_keywords = ['SELECT', 'WITH', 'GROUP BY', 'ORDER BY', 'LIMIT', 'HAVING', 'JOIN', 'FROM', 'WHERE', 'AS', 'IN', 'ON', 'AND', 'OR']

    def validate(self, sql):
        if not sql:
            return False, "Empty query generated."
        
        sql_upper = sql.upper()
        
        for keyword in self.forbidden_keywords:
            if re.search(rf'\b{keyword}\b', sql_upper):
                return False, f"Potentially unsafe keyword detected: {keyword}"
        
        if 'SELECT' not in sql_upper and 'WITH' not in sql_upper:
            return False, "Query must be a SELECT or WITH statement."
            
        return True, None
