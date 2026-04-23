import os
from agents.groq_client import GroqClient
from utils.logger import logger

class SuggestionsAgent:
    def __init__(self, groq_client):
        self.groq = groq_client
        self.prompt_template = self._load_prompt()

    def _load_prompt(self):
        path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'prompts', 'suggest_prompt.txt')
        with open(path, 'r') as f:
            return f.read()

    def generate_suggestions(self, question, insight):
        prompt = self.prompt_template.format(
            question=question,
            insight=insight
        )
        
        suggestions_raw = self.groq.get_completion(prompt)
        
        if not suggestions_raw:
            return []
            
        # Clean up lines
        suggestions = [s.strip() for s in suggestions_raw.split('\n') if s.strip() and '?' in s]
        return suggestions[:4]
