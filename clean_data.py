import pandas as pd
import numpy as np
import re
import argparse
import logging
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

def parse_date(val):
    """Robust date parser supporting multiple formats."""
    if pd.isna(val) or val == '':
        return pd.NaT
    
    formats = ['%Y-%m-%d', '%d/%m/%Y', '%m-%d-%Y', '%Y/%m/%d']
    for fmt in formats:
        try:
            return pd.to_datetime(val, format=fmt)
        except (ValueError, TypeError):
            continue
    
    # Try generic parser as a fallback
    try:
        return pd.to_datetime(val)
    except (ValueError, TypeError):
        logger.warning(f"Could not parse date: {val}")
        return pd.NaT

def is_valid_email(email):
    """Simple email validation regex."""
    if pd.isna(email) or not isinstance(email, str):
        return False
    # Basic regex for email validation
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email.strip()))

def clean_customers(df):
    """Clean customers dataframe."""
    logger.info("Cleaning customers data...")
    
    # 1. Parse signup_date
    df['signup_date'] = df['signup_date'].apply(parse_date)
    
    # 2. Deduplicate keeping latest signup_date
    df = df.sort_values(by='signup_date', ascending=False)
    df = df.drop_duplicates(subset=['customer_id'], keep='first')
    
    # 3. Trim name and lowercase email
    df['name'] = df['name'].str.strip()
    df['email'] = df['email'].str.strip().str.lower()
    
    # 4. Email validation
    df['is_valid_email'] = df['email'].apply(is_valid_email)
    
    # 5. Region: strip and fill 'Unknown'
    df['region'] = df['region'].str.strip().replace('', 'Unknown').fillna('Unknown')
    
    return df

def clean_orders(df):
    """Clean orders dataframe."""
    logger.info("Cleaning orders data...")
    
    # 1. Parse order_date
    df['order_date'] = df['order_date'].apply(parse_date)
    
    # 2. Drop unrecoverable rows (missing order_id or customer_id)
    df = df.dropna(subset=['order_id', 'customer_id'])
    
    # 3. Normalize status (lowercase)
    df['status'] = df['status'].str.strip().str.lower()
    
    # 4. Fill amount by product median
    df['amount'] = pd.to_numeric(df['amount'], errors='coerce')
    df['amount'] = df.groupby('product')['amount'].transform(lambda x: x.fillna(x.median()))
    
    # 5. Add order_year_month
    df['order_year_month'] = df['order_date'].dt.strftime('%Y-%m')
    
    return df

def main():
    parser = argparse.ArgumentParser(description="Clean raw data CSVs.")
    parser.add_argument("--input", type=str, default="data/raw", help="Input directory for raw CSVs")
    parser.add_argument("--output", type=str, default="data/processed", help="Output directory for cleaned CSVs")
    args = parser.parse_args()
    
    input_path = Path(args.input)
    output_path = Path(args.output)
    output_path.mkdir(parents=True, exist_ok=True)
    
    try:
        # Load raw data
        customers_raw = pd.read_csv(input_path / "customers.csv")
        orders_raw = pd.read_csv(input_path / "orders.csv")
        
        # Clean data
        customers_clean = clean_customers(customers_raw)
        orders_clean = clean_orders(orders_raw)
        
        # Save cleaned data
        customers_clean.to_csv(output_path / "customers_clean.csv", index=False)
        orders_clean.to_csv(output_path / "orders_clean.csv", index=False)
        
        # Print report
        print("\n--- Cleaning Report ---")
        print(f"Customers: {len(customers_raw)} raw -> {len(customers_clean)} clean")
        print(f"Orders: {len(orders_raw)} raw -> {len(orders_clean)} clean")
        print(f"Invalid emails found: {(~customers_clean['is_valid_email']).sum()}")
        print(f"Cleaned files saved to: {output_path}")
        
    except FileNotFoundError as e:
        logger.error(f"File not found: {e}")
    except Exception as e:
        logger.error(f"An error occurred: {e}")

if __name__ == "__main__":
    main()
