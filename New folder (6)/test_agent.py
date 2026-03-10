from agent.agent import BIAgent

def main():
    print("Testing BIAgent Initialization...")
    agent = BIAgent()
    
    print("Forcing Data Refresh (Loading CSV fallbacks)...")
    agent._refresh_data()
    
    print(f"Deals loaded: len {len(agent.deals_clean)}")
    print(f"Work Orders loaded: len {len(agent.wo_clean)}")
    print("Issues check:", agent.issues)
    print("Verification complete.")

if __name__ == "__main__":
    main()
