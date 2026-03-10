import requests
import pandas as pd
import json
from config.settings import (
    MONDAY_API_KEY, MONDAY_API_URL, DEALS_CSV, WORK_ORDERS_CSV,
    MONDAY_WORK_ORDERS_BOARD_ID, MONDAY_DEALS_BOARD_ID,
    WORK_ORDERS_COLUMN_MAP
)

def execute_graphql_query(query: str, variables: dict = None):
    """Executes a GraphQL query against the Monday.com API."""
    headers = {
        "Authorization": MONDAY_API_KEY,
        "API-Version": "2024-01",
        "Content-Type": "application/json"
    }
    
    payload = {"query": query}
    if variables:
        payload["variables"] = variables
        
    try:
        response = requests.post(MONDAY_API_URL, headers=headers, json=payload)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Monday API request failed: {e}")
        return None

def fetch_board_data(board_id: str, column_map: dict = None):
    """Fetches items and column values for a specific board.
    
    Uses column IDs instead of titles for mapping to avoid issues with
    duplicate/generic column titles on Monday.com boards.
    
    Args:
        board_id: The Monday.com board ID.
        column_map: Optional dict mapping column_id -> descriptive_name.
                    If provided, columns are renamed using IDs instead of titles.
    """
    query = """
    query ($boardId: [ID!]) {
      boards(ids: $boardId) {
        name
        items_page(limit: 500) {
          items {
            id
            name
            column_values {
              id
              text
              column {
                title
              }
            }
          }
        }
      }
    }
    """
    
    variables = {"boardId": [board_id]}
    data = execute_graphql_query(query, variables)
    
    if data and "data" in data and "boards" in data["data"] and len(data["data"]["boards"]) > 0:
        board = data["data"]["boards"][0]
        items = board.get("items_page", {}).get("items", [])
        
        # Flatten the data into a list of dictionaries
        flattened_data = []
        for item in items:
            row = {"Item ID": item["id"], "Deal name masked": item["name"]}
            for col in item.get("column_values", []):
                col_id = col.get("id", "")
                # Use column_map (by ID) if provided, otherwise fall back to title
                if column_map and col_id in column_map:
                    col_name = column_map[col_id]
                else:
                    col_name = col.get("column", {}).get("title", col_id)
                row[col_name] = col.get("text", "")
            flattened_data.append(row)
            
        return pd.DataFrame(flattened_data)
    
    return pd.DataFrame()

def discover_boards():
    """Fetches all boards to find Deals and Work Orders boards."""
    query = """
    query {
      boards(limit: 50) {
        id
        name
      }
    }
    """
    data = execute_graphql_query(query)
    boards = {}
    if data and "data" in data and "boards" in data["data"]:
        for board in data["data"]["boards"]:
            boards[board["name"]] = board["id"]
    return boards

def _enrich_with_csv_financials(monday_df: pd.DataFrame) -> pd.DataFrame:
    """Enriches live Monday.com Work Orders data with financial columns from CSV.
    
    Monday.com board only has operational data (status, dates, sector).
    Financial data (billed value, amount pending, etc.) only exists in the CSV.
    This function merges them using 'Serial #' as the join key.
    """
    try:
        csv_df = pd.read_csv(WORK_ORDERS_CSV)
    except FileNotFoundError:
        print(f"  Warning: CSV {WORK_ORDERS_CSV} not found, financial data will be missing.")
        return monday_df
    
    # Financial columns to pull from CSV
    financial_cols = [
        'Serial #',
        'Amount in Rupees (Excl of GST) (Masked)',
        'Amount in Rupees (Incl of GST) (Masked)',
        'Billed Value in Rupees (Excl of GST.) (Masked)',
        'Billed Value in Rupees (Incl of GST.) (Masked)',
        'Collected Amount in Rupees (Incl of GST.) (Masked)',
        'Amount to be billed in Rs. (Exl. of GST) (Masked)',
        'Amount to be billed in Rs. (Incl. of GST) (Masked)',
        'Amount Receivable (Masked)',
        'Invoice Status',
        'Billing Status',
        'WO Status (billed)',
        'Collection status',
    ]
    
    # Only keep columns that actually exist in the CSV
    available_financial_cols = [c for c in financial_cols if c in csv_df.columns]
    
    if not available_financial_cols or 'Serial #' not in csv_df.columns:
        print("  Warning: CSV missing 'Serial #' or financial columns.")
        return monday_df
    
    csv_financials = csv_df[available_financial_cols].copy()
    
    # Merge on Serial # (the work order ID like SDPLDEAL-075)
    if 'Serial #' in monday_df.columns:
        merged = monday_df.merge(
            csv_financials,
            on='Serial #',
            how='left',
            suffixes=('', '_csv')
        )
        n_matched = merged['Serial #'].notna().sum()
        print(f"  -> Enriched with CSV financial data ({n_matched} rows matched on Serial #)")
        return merged
    else:
        print("  Warning: Monday.com data missing 'Serial #' column, cannot merge financials.")
        return monday_df

def get_deals_board_data() -> pd.DataFrame:
    """Gets deals board data from Monday.com or fallback to CSV."""
    
    # If a Deals board ID is explicitly configured, use it
    if MONDAY_DEALS_BOARD_ID:
        print(f"Fetching Deals from Monday.com board ID: {MONDAY_DEALS_BOARD_ID}")
        df = fetch_board_data(MONDAY_DEALS_BOARD_ID)
        if not df.empty:
            print(f"  -> Retrieved {len(df)} deal rows from Monday.com")
            return df
    else:
        # Try to auto-discover a deals board
        boards = discover_boards()
        for name, b_id in boards.items():
            if "deal" in name.lower() or "pipeline" in name.lower() or "funnel" in name.lower():
                print(f"Auto-discovered Deals board: '{name}' (ID: {b_id})")
                df = fetch_board_data(b_id)
                if not df.empty:
                    print(f"  -> Retrieved {len(df)} deal rows from Monday.com")
                    return df
                break
            
    # Fallback to CSV
    print("No Deals board found on Monday.com. Using local CSV data...")
    try:
        return pd.read_csv(DEALS_CSV)
    except FileNotFoundError:
        print(f"Error: {DEALS_CSV} not found.")
        return pd.DataFrame()

def get_work_orders_board_data() -> pd.DataFrame:
    """Gets work orders board data from Monday.com or fallback to CSV.
    
    Fetches live operational data (status, dates, sector) from Monday.com,
    then enriches with financial data (billed value, amount pending) from CSV
    since the Monday.com board does not contain financial columns.
    """
    
    # If a Work Orders board ID is explicitly configured, use it
    if MONDAY_WORK_ORDERS_BOARD_ID:
        print(f"Fetching Work Orders from Monday.com board ID: {MONDAY_WORK_ORDERS_BOARD_ID}")
        df = fetch_board_data(MONDAY_WORK_ORDERS_BOARD_ID, column_map=WORK_ORDERS_COLUMN_MAP)
        if not df.empty:
            print(f"  -> Retrieved {len(df)} work order rows from Monday.com (LIVE)")
            # Enrich with financial data from CSV
            df = _enrich_with_csv_financials(df)
            return df
    else:
        # Try to auto-discover a work orders board
        boards = discover_boards()
        for name, b_id in boards.items():
            if "work order" in name.lower() or "tracker" in name.lower():
                print(f"Auto-discovered Work Orders board: '{name}' (ID: {b_id})")
                df = fetch_board_data(b_id, column_map=WORK_ORDERS_COLUMN_MAP)
                if not df.empty:
                    print(f"  -> Retrieved {len(df)} work order rows from Monday.com")
                    df = _enrich_with_csv_financials(df)
                    return df
                break
            
    # Fallback to CSV
    print("Falling back to local Work Orders CSV data...")
    try:
        return pd.read_csv(WORK_ORDERS_CSV)
    except FileNotFoundError:
        print(f"Error: {WORK_ORDERS_CSV} not found.")
        return pd.DataFrame()
