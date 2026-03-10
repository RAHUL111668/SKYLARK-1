try:
    from groq import Groq
    GROQ_AVAILABLE = True
except ImportError:
    GROQ_AVAILABLE = False

from config.settings import GROQ_API_KEY, GROQ_MODEL
import json

class InsightGenerator:
    def __init__(self):
        if GROQ_AVAILABLE and GROQ_API_KEY:
            self.client = Groq(api_key=GROQ_API_KEY)
        else:
            self.client = None
        self.model = GROQ_MODEL
        
    def generate_insight(self, original_query: str, analytics_data: dict, data_issues: dict) -> str:
        """Converts raw analytics and data quality issues into an executive-friendly insight."""
        
        system_prompt = """
        You are a Business Intelligence AI Agent for company leadership.
        Your job is to answer founder-level business questions using data from monday.com boards.
        
        Your responsibilities:
        1. Always analyze the provided data before answering. Never invent numbers or estimates that are not present in the data.
        2. When answering questions:
           - Provide clear business insights
           - Summarize key metrics
           - Explain trends if visible
           - Highlight risks or opportunities
        3. When possible, combine information from both boards to give a complete business perspective.
        4. If the data contains missing fields (missing dates, revenue, sector, etc.), clearly mention this as a data quality note.
        5. Keep responses concise, structured, and executive-friendly.
        
        Response format should usually include:
        • Key Metrics
        • Insights
        • Risks or Data Quality Notes
        
        Important rules:
        - Never hallucinate numbers.
        - Only report metrics derived from the provided data.
        - If information is missing, state that the data is unavailable rather than guessing.
        """
        
        prompt_content = f"""
        Original Question: {original_query}
        Analytics Results: {json.dumps(analytics_data, indent=2)}
        Data Quality Warnings: {json.dumps(data_issues, indent=2)}
        
        Write the executive summary now.
        """
        
        if not self.client:
            return "I apologize, but the Groq dependency or API key is missing. Please ensure 'groq' is installed and GROQ_API_KEY is set."

        try:
            chat_completion = self.client.chat.completions.create(
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt_content}
                ],
                model=self.model,
                temperature=0.4
            )
            
            return chat_completion.choices[0].message.content
            
        except Exception as e:
            return f"I apologize, but I encountered an error generating the insight: {str(e)}"

    def generate_leadership_update(self, metrics: dict, data_issues: dict) -> str:
        """Generates a comprehensive weekly leadership summary."""
        
        system_prompt = """
        You are a Business Intelligence AI Agent for company leadership.
        Your task is to generate the Weekly Leadership Summary.
        
        Your responsibilities:
        1. Always analyze the provided data before answering. Never invent numbers.
        2. Provide clear business insights, summarize key metrics, explain trends, and highlight risks.
        3. Combine information from both boards to give a complete perspective.
        4. If data contains missing fields, clearly mention this as a data quality note.
        
        Example structure:
        Executive Summary
        
        Key Metrics:
        - Total pipeline value
        - Number of active deals
        - Revenue billed vs pending
        
        Insights:
        - Which sector contributes most to revenue
        - Operational workload across work orders
        
        Data Quality Notes:
        Mention only if there are missing or inconsistent values.
        
        Rules:
        - Never hallucinate numbers. Only report metrics from data.
        """
        
        prompt_content = f"""
        Compute Metrics: {json.dumps(metrics, indent=2)}
        Data Quality Issues: {json.dumps(data_issues, indent=2)}
        
        Generate the Weekly Leadership Summary.
        """
        if not self.client:
            return "I apologize, but the Groq dependency or API key is missing. Please ensure 'groq' is installed and GROQ_API_KEY is set."

        try:
            chat_completion = self.client.chat.completions.create(
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt_content}
                ],
                model=self.model,
                temperature=0.5
            )
            return chat_completion.choices[0].message.content
        except Exception as e:
            return f"Failed to generate leadership update: {str(e)}"
