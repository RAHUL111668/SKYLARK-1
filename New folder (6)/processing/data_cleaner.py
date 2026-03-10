import pandas as pd
import numpy as np

def clean_deals_data(df: pd.DataFrame) -> pd.DataFrame:
    """Cleans and normalizes the Deals board data."""
    if df.empty:
        return df
        
    df_clean = df.copy()
    
    # 1. Standardize column names (lowercase, replace spaces with underscores)
    df_clean.columns = [str(c).lower().strip().replace(' ', '_').replace('_(a)', '').replace('/', '_') for c in df_clean.columns]
    
    # Typical columns we want to ensure exist based on the CSV:
    # 'deal_name', 'deal_value' (masked_deal_value), 'sector' (sector_service), 'stage' (deal_stage), 'expected_close_date' (tentative_close_date)
    
    col_mapping = {
        'masked_deal_value': 'deal_value',
        'sector_service': 'sector',
        'deal_stage': 'stage',
        'tentative_close_date': 'expected_close_date',
        'deal_name_masked': 'deal_name', # In case another name exists
        'client_code': 'client_name', # Based on CSV
        'owner_code': 'sales_owner', # Based on CSV
        'closure_probability': 'closure_probability'
    }
    
    df_clean.rename(columns=col_mapping, inplace=True)
    
    # 2. Add missing essential columns if they don't exist
    essential_cols = ['deal_name', 'deal_value', 'sector', 'stage', 'expected_close_date', 'client_name', 'sales_owner', 'deal_status', 'closure_probability']
    for col in essential_cols:
        if col not in df_clean.columns:
            df_clean[col] = pd.NA
            
    # 3. Handle missing/null values
    df_clean['deal_name'] = df_clean['deal_name'].fillna('Unknown Deal')
    df_clean['sector'] = df_clean['sector'].fillna('Unknown Sector')
    df_clean['stage'] = df_clean['stage'].fillna('Unknown Stage')
    df_clean['deal_status'] = df_clean['deal_status'].fillna('Unknown Status')
    df_clean['closure_probability'] = df_clean['closure_probability'].fillna('Unknown')
    
    # 4. Standardize Sector Names (Title case, stripping whitespace)
    df_clean['sector'] = df_clean['sector'].astype(str).str.strip().str.title()
    
    # 5. Handle Numeric Deal Value
    # Convert deal_value to numeric, replacing errors or 'NA' with 0
    df_clean['deal_value'] = pd.to_numeric(df_clean['deal_value'], errors='coerce').fillna(0)
    
    # 6. Normalize Dates
    # Convert dates to datetime objects, invalid dates become NaT
    df_clean['expected_close_date'] = pd.to_datetime(df_clean['expected_close_date'], errors='coerce')
    
    return df_clean

def clean_work_orders_data(df: pd.DataFrame) -> pd.DataFrame:
    """Cleans and normalizes the Work Orders board data."""
    if df.empty:
        return df
        
    df_clean = df.copy()
    
    # 1. Standardize column names
    # Fix unnamed columns if CSV had an empty first row
    if 'unnamed:_0' in [str(c).lower().strip() for c in df_clean.columns] and len(df_clean) > 0:
        df_clean.columns = [str(c).lower().strip().replace(' ', '_').replace('/', '_') for c in df_clean.iloc[0]]
        df_clean = df_clean.drop(0).reset_index(drop=True)
    else:
        df_clean.columns = [str(c).lower().strip().replace(' ', '_').replace('/', '_') for c in df_clean.columns]
    
    # Typical columns from CSV:
    # 'deal_name_masked', 'customer_name_code', 'serial_#', 'execution_status', 'probable_start_date', 'probable_end_date', 'sector'
    # 'billed_value_in_rupees_(excl_of_gst.)_(masked)', 'amount_to_be_billed_in_rs._(exl._of_gst)_(masked)'
    
    col_mapping = {
        'serial_#': 'work_order_id',
        'customer_name_code': 'client_name',
        'execution_status': 'status',
        'probable_start_date': 'project_start',
        'probable_end_date': 'expected_delivery',
        'deal_name_masked': 'deal_name',
        'billed_value_in_rupees_(excl_of_gst.)_(masked)': 'amount_billed',
        'amount_to_be_billed_in_rs._(exl._of_gst)_(masked)': 'amount_pending',
        'collection_date': 'collection_date',
        'billing_status': 'billing_status',
        'invoice_status': 'invoice_status'
    }
    
    df_clean.rename(columns=col_mapping, inplace=True)
    
    # 2. Add missing essential columns
    essential_cols = ['work_order_id', 'client_name', 'sector', 'status', 'project_start', 'expected_delivery', 'amount_billed', 'amount_pending', 'billing_status', 'invoice_status', 'collection_date']
    for col in essential_cols:
        if col not in df_clean.columns:
            df_clean[col] = pd.NA
            
    # 3. Handle missing values
    df_clean['work_order_id'] = df_clean['work_order_id'].fillna('Unknown ID')
    df_clean['sector'] = df_clean['sector'].fillna('Unknown Sector')
    df_clean['status'] = df_clean['status'].fillna('Unknown')
    
    # 4. Standardize Text Formats
    df_clean['sector'] = df_clean['sector'].astype(str).str.strip().str.title()
    df_clean['status'] = df_clean['status'].astype(str).str.strip().str.title()
    
    # 5. Normalize Dates
    df_clean['project_start'] = pd.to_datetime(df_clean['project_start'], errors='coerce')
    df_clean['expected_delivery'] = pd.to_datetime(df_clean['expected_delivery'], errors='coerce')
    
    # 6. Determine Completion Status
    # Assuming 'Completed' or 100% means True, otherwise False. 
    # We will compute a bool flag for completion.
    df_clean['completion_status'] = df_clean['status'].apply(lambda x: True if 'complete' in str(x).lower() else False)
    
    # 7. Coerce Revenue Numbers to numeric
    for col in ['amount_billed', 'amount_pending']:
        df_clean[col] = pd.to_numeric(df_clean[col], errors='coerce').fillna(0)
    
    return df_clean

def check_data_quality(deals_df: pd.DataFrame, wo_df: pd.DataFrame) -> dict:
    """Returns a dictionary indicating potential data quality issues that should be reported to the user."""
    issues = {}
    
    if not deals_df.empty:
        missing_close_dates = deals_df['expected_close_date'].isna().sum()
        if missing_close_dates > 0:
            issues['deals_missing_dates'] = f"{missing_close_dates} deals are missing expected close dates which may affect forecasting."
            
        missing_values = (deals_df['deal_value'] == 0).sum()
        if missing_values > 0:
            issues['deals_missing_value'] = f"{missing_values} deals have zero or missing revenue numbers."
            
    if not wo_df.empty:
        missing_delivery = wo_df['expected_delivery'].isna().sum()
        if missing_delivery > 0:
            issues['wo_missing_dates'] = f"{missing_delivery} work orders are missing expected delivery dates."
            
    return issues
