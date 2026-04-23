import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

class GroqClient:
    def __init__(self, model="llama-3.3-70b-versatile"):
        self.api_key = os.getenv("GROQ_API_KEY")
        if not self.api_key:
            raise ValueError("GROQ_API_KEY not found in environment variables.")
        self.client = Groq(api_key=self.api_key)
        self.model = model

    def get_completion(self, prompt, system_prompt="You are a helpful assistant."):
        """Sends a prompt to Groq and returns the completion."""
        try:
            chat_completion = self.client.chat.completions.create(
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt},
                ],
                model=self.model,
                temperature=0, # Keep it deterministic for SQL generation
            )
            return chat_completion.choices[0].message.content
        except Exception as e:
            return f"Error calling Groq API: {str(e)}"
