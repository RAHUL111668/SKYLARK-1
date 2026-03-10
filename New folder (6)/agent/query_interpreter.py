import json
import os

try:
    from groq import Groq
    GROQ_AVAILABLE = True
except ImportError:
    GROQ_AVAILABLE = False

from config.settings import GROQ_API_KEY, GROQ_MODEL

class QueryInterpreter:
    def __init__(self):
        if GROQ_AVAILABLE and GROQ_API_KEY:
            self.client = Groq(api_key=GROQ_API_KEY)
        else:
            self.client = None
        self.model = GROQ_MODEL
        
    def interpret_query(self, user_query: str) -> dict:
        """Uses Groq to extract structured intent from a natural language query."""
        
        system_prompt = """
        You are a smart business intelligence query interpreter for a company named Skylark.
        You take natural language questions about Monday.com boards (Deals Pipeline and Work Orders) 
        and extract the structured intent.
        
        Extract the intent into a JSON object with the following keys:
        - metric: The main business metric requested (e.g., "pipeline_value", "revenue_by_sector", 
          "deal_stage_distribution", "work_order_completion_rate", "delayed_projects", 
          "operational_workload", "deals_closing_quarter", "revenue_billed_vs_pending", "unknown")
        - sector: The specific sector mentioned (e.g., "energy", "mining", "renewables", "railways", "powerline"), or null if none.
        - time_period: The time frame mentioned (e.g., "quarter", "month", "year", "all"), or null if none.
        - board_source: Which board data should answer this question ("deals", "work_orders", "both").
        
        Return ONLY valid JSON.
        """
        
        if not self.client:
            print("Warning: Groq client not initialized (missing package or API key).")
            return {"metric": "unknown", "sector": None, "time_period": None, "board_source": "both"}

        try:
            chat_completion = self.client.chat.completions.create(
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": f"Extract intent for: {user_query}"}
                ],
                model=self.model,
                response_format={"type": "json_object"},
                temperature=0.0
            )
            
            response_text = chat_completion.choices[0].message.content
            return json.loads(response_text)
            
        except Exception as e:
            print(f"Error interpreting query: {e}")
            return {"metric": "unknown", "sector": None, "time_period": None, "board_source": "both"}
