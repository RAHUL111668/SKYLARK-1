from integrations.monday_api import get_deals_board_data, get_work_orders_board_data
from processing.data_cleaner import clean_deals_data, clean_work_orders_data, check_data_quality
from processing.metrics_engine import MetricsEngine
from agent.query_interpreter import QueryInterpreter
from agent.insight_generator import InsightGenerator

class BIAgent:
    """Central orchestrator for the Business Intelligence Agent."""
    
    def __init__(self):
        self.interpreter = QueryInterpreter()
        self.generator = InsightGenerator()
        
        # We will load data lazily to keep init fast
        self.deals_clean = None
        self.wo_clean = None
        self.engine = None
        self.issues = {}
        
    def _refresh_data(self):
        """Fetches and cleans data from Monday.com."""
        raw_deals = get_deals_board_data()
        raw_wo = get_work_orders_board_data()
        
        self.deals_clean = clean_deals_data(raw_deals)
        self.wo_clean = clean_work_orders_data(raw_wo)
        
        self.issues = check_data_quality(self.deals_clean, self.wo_clean)
        self.engine = MetricsEngine(self.deals_clean, self.wo_clean)
        
    def process_query(self, query: str) -> str:
        """Takes a natural language query and returns an insight."""
        if self.engine is None:
            self._refresh_data()
            
        # 1. Interpret Query
        intent = self.interpreter.interpret_query(query)
        metric = intent.get("metric")
        sector_filter = intent.get("sector")
        
        billed_pending = self.engine.get_revenue_billed_vs_pending()
        analytics_result = {
            "core_metrics": {
                "pipeline_value": self.engine.calculate_pipeline_value(),
                "number_of_active_deals": self.engine.get_number_of_active_deals(),
                "revenue_billed": billed_pending["billed"],
                "revenue_pending": billed_pending["pending"]
            }
        }
        
        # Filter logic (Simplified for sector)
        original_deals = self.engine.deals_df
        original_wo = self.engine.wo_df
        
        if sector_filter:
            # temporally override dataframes in engine for sector specific queries
            filtered_deals = self.deals_clean[self.deals_clean['sector'].str.lower() == sector_filter.lower()]
            filtered_wo = self.wo_clean[self.wo_clean['sector'].str.lower() == sector_filter.lower()]
            self.engine = MetricsEngine(filtered_deals, filtered_wo)
        
        # 2. Compute Metrics based on intent
        if metric == "pipeline_value":
            analytics_result["pipeline_value"] = self.engine.calculate_pipeline_value()
        elif metric == "revenue_by_sector":
            analytics_result["revenue_by_sector"] = self.engine.revenue_by_sector()
        elif metric == "deal_stage_distribution":
            analytics_result["deal_stage_distribution"] = self.engine.deal_stage_distribution()
        elif metric == "work_order_completion_rate":
            analytics_result["completed_work_orders_percentage"] = self.engine.work_order_completion_rate()
        elif metric == "delayed_projects":
            analytics_result["delayed_projects_count"] = len(self.engine.detect_delayed_projects())
            analytics_result["delayed_projects_details"] = self.engine.detect_delayed_projects()[:5] # top 5
        elif metric == "operational_workload":
            analytics_result["active_workload_by_sector"] = self.engine.operational_workload_per_sector()
        elif metric == "deals_closing_quarter":
            analytics_result["deals_closing_this_quarter"] = self.engine.get_deals_closing_this_quarter()
        elif metric == "revenue_billed_vs_pending":
            pass # Already covered in core_metrics
        else:
            # Fallback - compute a general overview
            analytics_result["delayed_projects"] = len(self.engine.detect_delayed_projects())
            
        # Restore dataframes if they were filtered
        if sector_filter:
            self.engine = MetricsEngine(original_deals, original_wo)

        # 3. Generate Insight
        insight = self.generator.generate_insight(query, analytics_result, self.issues)
        return insight

    def get_leadership_update(self) -> str:
        """Generates the weekly leadership update."""
        if self.engine is None:
            self._refresh_data()
        
        billed_pending = self.engine.get_revenue_billed_vs_pending()
        metrics = {
            "Total Pipeline Value": self.engine.calculate_pipeline_value(),
            "Number of Active Deals": self.engine.get_number_of_active_deals(),
            "Revenue Billed": billed_pending['billed'],
            "Revenue Pending": billed_pending['pending'],
            "Revenue by Sector": self.engine.revenue_by_sector(),
            "Operational Workload by Sector": self.engine.operational_workload_per_sector(),
            "Deals Closing This Quarter": self.engine.get_deals_closing_this_quarter(),
            "Delayed Work Orders": len(self.engine.detect_delayed_projects()),
            "Work Order Completion Rate": f"{self.engine.work_order_completion_rate():.1f}%"
        }
        
        return self.generator.generate_leadership_update(metrics, self.issues)
