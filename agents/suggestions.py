from .groq_client import GroqClient

class SuggestionsAgent:
    def __init__(self, model="gemma2-9b-it"): # Use Gemma for faster, simpler suggestions
        self.client = GroqClient(model=model)

    def get_follow_up_questions(self, user_question, current_query):
        """Generates 3-4 relevant follow-up questions based on the current context."""
        system_prompt = """
        You are a Business Intelligence assistant. Based on the user's current question and the data they are looking at, suggest 3-4 relevant follow-up questions they might want to ask next.
        
        Guidelines:
        1. Keep suggestions brief and actionable.
        2. Ensure they are logically related to the current query.
        3. Format them as a simple bulleted list.
        4. Return ONLY the list items, no header or introductory text.
        """
        
        prompt = f"""
        Current Question: {user_question}
        Current Query: {current_query}
        
        Suggest follow-up questions:
        """
        
        suggestions = self.client.get_completion(prompt, system_prompt)
        # Split into a list
        suggestion_list = [s.strip('- ').strip() for s in suggestions.split('\n') if s.strip()]
        return suggestion_list[:4]
