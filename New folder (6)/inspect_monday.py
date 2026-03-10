from integrations.monday_api import discover_boards, fetch_board_data
import pandas as pd

def inspect_boards():
    print("Discovering boards...")
    boards = discover_boards()
    if not boards:
        print("No boards found. Check your MONDAY_API_KEY in .env")
        return

    print(f"Found {len(boards)} boards:")
    for name, b_id in boards.items():
        print(f"- {name} (ID: {b_id})")
        df = fetch_board_data(b_id)
        if not df.empty:
            print(f"  Columns: {list(df.columns)}")
            print(f"  First row: {df.iloc[0].to_dict()}")
        else:
            print("  Board is empty.")
        print("-" * 20)

if __name__ == "__main__":
    inspect_boards()
