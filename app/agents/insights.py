from .groq_client import GroqClient

class InsightsAgent:
    def __init__(self, model="mixtral-8x7b-32768"): # Use Mixtral for reasoning/insights
        self.client = GroqClient(model=model)

    def generate_insights(self, user_question, sql_query, data_summary):
        """Generates business insights from the query results."""
        system_prompt = """
        You are a expert Business Data Analyst. Your task is to explain the results of a SQL query in simple, professional business language.
        
        Guidelines:
        1. Summarize the key findings from the data.
        2. Identify trends or anomalies if visible.
        3. Provide actionable business recommendations if applicable.
        4. Keep it concise but insightful.
        5. Use a professional tone.
        """
        
        prompt = f"""
        User Question: {user_question}
        SQL Query: {sql_query}
        Data Summary (Top 10 rows or aggregation):
        {data_summary}
        
        Please provide business insights:
        """
        
        insights = self.client.get_completion(prompt, system_prompt)
        return insights
