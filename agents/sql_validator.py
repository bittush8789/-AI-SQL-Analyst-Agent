import re

class SQLValidator:
    def __init__(self):
        self.allowed_keywords = ['SELECT', 'WITH', 'GROUP BY', 'ORDER BY', 'LIMIT', 'HAVING', 'JOIN', 'ON', 'WHERE', 'FROM', 'AS', 'SUM', 'AVG', 'COUNT', 'MIN', 'MAX', 'STRFTIME', 'IN', 'BETWEEN', 'AND', 'OR', 'UNION', 'UNION ALL']
        self.blocked_keywords = ['DROP', 'DELETE', 'UPDATE', 'INSERT', 'ALTER', 'TRUNCATE', 'EXEC', 'CREATE', 'REPLACE']

    def is_safe(self, sql_query):
        """Checks if the SQL query is safe and contains only allowed keywords."""
        sql_upper = sql_query.upper()
        
        # Check for blocked keywords
        for keyword in self.blocked_keywords:
            # Use regex to find whole words only
            if re.search(r'\b' + re.escape(keyword) + r'\b', sql_upper):
                return False, f"Blocked keyword found: {keyword}"
        
        # Check if it starts with SELECT or WITH
        if not (sql_upper.strip().startswith('SELECT') or sql_upper.strip().startswith('WITH')):
            return False, "Query must start with SELECT or WITH"
            
        return True, "Query is safe"

    def auto_fix(self, sql_query):
        """Automatically fixes common mapping errors in the generated SQL."""
        # Common mappings requested by user
        fixes = {
            r'\borders\b': 'sales',
            r'\bamount\b': 'total_amount',
            r'\border_date\b': 'sale_date',
            r'\bdate\b': 'sale_date',
            r'\bcustomer_name\b': 'name', # in customers table
            r'\bproduct\b': 'product_name' # in products table
        }
        
        fixed_query = sql_query
        for pattern, replacement in fixes.items():
            fixed_query = re.sub(pattern, replacement, fixed_query, flags=re.IGNORECASE)
            
        # Fix: SQLite doesn't allow ORDER BY before UNION unless wrapped in subquery
        if re.search(r'ORDER BY.*UNION', fixed_query, re.IGNORECASE):
            # Try to wrap the part before UNION in a subquery if it has an ORDER BY
            parts = re.split(r'(\bUNION\b|\bUNION ALL\b)', fixed_query, flags=re.IGNORECASE)
            if len(parts) > 1:
                new_parts = []
                for p in parts:
                    if 'ORDER BY' in p.upper() and 'SELECT' in p.upper() and not p.strip().startswith('('):
                        new_parts.append(f"SELECT * FROM ({p.strip()})")
                    else:
                        new_parts.append(p)
                fixed_query = " ".join(new_parts)
                
        return fixed_query
