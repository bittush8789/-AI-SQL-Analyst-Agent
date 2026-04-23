import os
from agents.groq_client import GroqClient
from utils.db import get_schema_info
from utils.logger import logger

class NLToSQL:
    def __init__(self, groq_client):
        self.groq = groq_client
        self.prompt_template = self._load_prompt()

    def _load_prompt(self):
        path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'prompts', 'sql_prompt.txt')
        with open(path, 'r') as f:
            return f.read()

    def generate_sql(self, question):
        schema = get_schema_info()
        prompt = self.prompt_template.format(schema=schema, question=question)
        
        sql = self.groq.get_completion(prompt)
        
        if sql:
            # Clean up the SQL if the model added markdown blocks
            sql = sql.replace('```sql', '').replace('```', '').strip()
        
        return sql
