import pandas as pd
from datetime import datetime

class MetricsEngine:
    """Computes business analytics metrics from cleaned pandas DataFrames."""
    
    def __init__(self, deals_df: pd.DataFrame, wo_df: pd.DataFrame):
        self.deals_df = deals_df
        self.wo_df = wo_df
        
    def calculate_pipeline_value(self) -> float:
        """Calculates total pipeline value (only active/open deals)."""
        if self.deals_df.empty:
            return 0.0
            
        # Consider 'Open' or 'In Progress' deals. Filter out 'Dead', 'Lost' or 'Won' if we just want pipeline.
        # But if we just want total active pipeline:
        active_pipeline = self.deals_df[self.deals_df['deal_status'].astype(str).str.lower().isin(['open', 'in progress'])]
        return active_pipeline['deal_value'].sum()

    def get_number_of_active_deals(self) -> int:
        """Returns the count of active deals."""
        if self.deals_df.empty:
            return 0
        active = self.deals_df[self.deals_df['deal_status'].astype(str).str.lower().isin(['open', 'in progress'])]
        return len(active)

    def get_revenue_billed_vs_pending(self) -> dict:
        """Calculates total revenue billed vs pending billing across work orders."""
        if self.wo_df.empty:
            return {"billed": 0.0, "pending": 0.0}
        return {
            "billed": self.wo_df['amount_billed'].sum(),
            "pending": self.wo_df['amount_pending'].sum()
        }

    def revenue_by_sector(self) -> dict:
        """Calculates revenue distribution by sector."""
        if self.deals_df.empty:
            return {}
            
        agg = self.deals_df.groupby('sector')['deal_value'].sum().to_dict()
        return agg

    def deal_stage_distribution(self) -> dict:
        """Returns the count of deals per stage."""
        if self.deals_df.empty:
            return {}
            
        agg = self.deals_df['stage'].value_counts().to_dict()
        return agg

    def work_order_completion_rate(self) -> float:
        """Calculates percentage of completed work orders."""
        if self.wo_df.empty:
            return 0.0
            
        total = len(self.wo_df)
        completed = self.wo_df['completion_status'].sum()
        return (completed / total) * 100 if total > 0 else 0.0

    def detect_delayed_projects(self) -> list:
        """Returns a list of work orders that are past their expected delivery date and not completed."""
        if self.wo_df.empty:
            return []
            
        current_date = pd.Timestamp(datetime.now())
        
        # Filter: not completed AND expected delivery is before today
        delayed = self.wo_df[
            (~self.wo_df['completion_status']) & 
            (self.wo_df['expected_delivery'].notna()) & 
            (self.wo_df['expected_delivery'] < current_date)
        ]
        
        # Return summary info of delayed projects
        delayed_list = delayed[['work_order_id', 'client_name', 'expected_delivery']].to_dict('records')
        
        # format timestamps to strings for JSON serialization later
        for item in delayed_list:
            item['expected_delivery'] = item['expected_delivery'].strftime('%Y-%m-%d')
            
        return delayed_list
        
    def operational_workload_per_sector(self) -> dict:
        """Counts active work orders per sector."""
        if self.wo_df.empty:
            return {}
            
        active_wo = self.wo_df[~self.wo_df['completion_status']]
        agg = active_wo['sector'].value_counts().to_dict()
        return agg

    def get_deals_closing_this_quarter(self) -> int:
        """Returns count of open deals closing in the current quarter."""
        if self.deals_df.empty:
            return 0
            
        current_date = pd.Timestamp(datetime.now())
        current_quarter = current_date.quarter
        current_year = current_date.year
        
        active_pipeline = self.deals_df[self.deals_df['deal_status'].astype(str).str.lower().isin(['open', 'in progress'])]
        
        closing_this_q = active_pipeline[
            (active_pipeline['expected_close_date'].dt.quarter == current_quarter) & 
            (active_pipeline['expected_close_date'].dt.year == current_year)
        ]
        
        return len(closing_this_q)
