import pandas as pd

deals = pd.read_csv("data/Deal_funnel_Data.csv")
deals.columns = [str(c).lower().strip().replace(' ', '_').replace('_(a)', '').replace('/', '_') for c in deals.columns]
print("Deals columns:")
print(list(deals.columns))

wo = pd.read_csv("data/Work_Order_Tracker_Data.csv")
wo.columns = [str(c).lower().strip().replace(' ', '_').replace('/', '_') for c in wo.columns]
print("\nWO columns:")
print(list(wo.columns))
