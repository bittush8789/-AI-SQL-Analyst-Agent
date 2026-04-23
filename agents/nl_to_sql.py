from .groq_client import GroqClient
from utils.schema_reader import get_database_schema

class NLToSQLAgent:
    def __init__(self, model="llama-3.3-70b-versatile"):
        self.client = GroqClient(model=model)
        self.schema = get_database_schema()

    def generate_sql(self, user_question):
        """Converts natural language question to SQL using Groq."""
        system_prompt = f"""
        You are an expert SQL assistant. Your task is to convert a natural language question into a valid SQLite query.
        
        The database schema is as follows:
        {self.schema}
        
        Rules:
        1. Use only the tables and columns provided in the schema.
        2. Return ONLY the SQL query. Do not include any explanations, markdown formatting (like ```sql), or additional text.
        3. Return exactly ONE valid SQL statement. Do not use semicolons to separate multiple statements.
        4. If the user asks for a comparison (e.g., comparing top items to average), use a single query with subqueries or CTEs. 
        5. IMPORTANT: SQLite does NOT allow 'ORDER BY' before 'UNION'. 
           - WRONG: SELECT ... ORDER BY ... LIMIT 5 UNION ALL SELECT ...
           - RIGHT: SELECT * FROM (SELECT ... ORDER BY ... LIMIT 5) UNION ALL SELECT ...
        6. Use realistic field names from the schema.
        7. For monthly trends, use strftime('%Y-%m', sale_date).
        8. Always limit results to a reasonable number (e.g., 100) unless specified otherwise.
        """
        
        prompt = f"User Question: {user_question}\nSQL Query:"
        
        sql_query = self.client.get_completion(prompt, system_prompt)
        
        if sql_query.startswith("Error calling Groq API"):
            raise Exception(sql_query)
            
        # Clean up any potential markdown formatting
        sql_query = sql_query.replace('```sql', '').replace('```', '').strip()
        return sql_query
