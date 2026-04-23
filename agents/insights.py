import os
from agents.groq_client import GroqClient
from utils.logger import logger

class InsightsAgent:
    def __init__(self, groq_client):
        self.groq = groq_client
        self.prompt_template = self._load_prompt()

    def _load_prompt(self):
        path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'prompts', 'insights_prompt.txt')
        with open(path, 'r') as f:
            return f.read()

    def generate_insights(self, question, sql, df):
        if df is None or df.empty:
            return "No data found to generate insights."
            
        # Limit data for prompt context
        data_str = df.head(20).to_string()
        
        prompt = self.prompt_template.format(
            question=question,
            sql=sql,
            data=data_str
        )
        
        insights = self.groq.get_completion(prompt)
        return insights
