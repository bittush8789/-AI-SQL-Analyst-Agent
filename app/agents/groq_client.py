import os
import time
import logging
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger('llmops')

class GroqClient:
    def __init__(self, model="llama-3.3-70b-versatile", temperature=0.1, max_tokens=1024):
        self.api_key = os.getenv("GROQ_API_KEY")
        if not self.api_key:
            raise ValueError("GROQ_API_KEY not found in environment variables.")
        
        self.client = Groq(api_key=self.api_key)
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        
        # Metrics tracking
        self.total_tokens = 0
        self.total_requests = 0
        self.total_latency = 0

    def get_completion(self, prompt, system_prompt=None, retries=3, timeout=30):
        """
        Production-grade completion method with:
        - Retry logic
        - Latency tracking
        - Error handling
        - Fallback support
        """
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        last_error = None
        for attempt in range(retries):
            start_time = time.time()
            try:
                self.total_requests += 1
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    temperature=self.temperature,
                    max_tokens=self.max_tokens,
                    timeout=timeout
                )
                
                latency = time.time() - start_time
                self.total_latency += latency
                
                usage = response.usage
                self.total_tokens += usage.total_tokens
                
                logger.info(f"LLM Success | Model: {self.model} | Latency: {latency:.2f}s | Tokens: {usage.total_tokens}")
                
                return response.choices[0].message.content

            except Exception as e:
                last_error = e
                wait_time = 2 ** attempt # Exponential backoff
                logger.warning(f"LLM Attempt {attempt + 1} failed: {str(e)}. Retrying in {wait_time}s...")
                time.sleep(wait_time)

        logger.error(f"LLM Final Failure after {retries} retries: {str(last_error)}")
        return f"Error calling Groq API: {str(last_error)}"

    def get_metrics(self):
        avg_latency = self.total_latency / self.total_requests if self.total_requests > 0 else 0
        # Simple cost estimation for Llama-3-70b ($0.59 / 1M tokens)
        estimated_cost = (self.total_tokens / 1_000_000) * 0.59
        
        return {
            "total_requests": self.total_requests,
            "total_tokens": self.total_tokens,
            "avg_latency": f"{avg_latency:.2f}s",
            "estimated_cost_usd": f"${estimated_cost:.6f}"
        }
