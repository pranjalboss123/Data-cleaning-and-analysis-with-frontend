import pandas as pd
import numpy as np
import argparse
import logging
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

def analyze_data(input_dir, products_file, output_dir):
    """Analyze cleaned data and generate reports."""
    input_path = Path(input_dir)
    output_path = Path(output_dir)
    products_path = Path(products_file)
    
    try:
        # Load cleaned data
        customers = pd.read_csv(input_path / "customers_clean.csv")
        orders = pd.read_csv(input_path / "orders_clean.csv")
        products = pd.read_csv(products_path)
        
        # Ensure order_date is datetime
        orders['order_date'] = pd.to_datetime(orders['order_date'])
        
        # 1. Merge orders onto customers
        # First merge orders with customers
        merged_df = pd.merge(orders, customers, on='customer_id', how='left')
        
        # 2. Merge products onto merged_df
        # Use orders.product == products.product_name
        merged_df = pd.merge(merged_df, products, left_on='product', right_on='product_name', how='left')
        
        # 3. Monthly Revenue (completed orders only)
        completed_orders = merged_df[merged_df['status'] == 'completed'].copy()
        monthly_revenue = completed_orders.groupby('order_year_month')['amount'].sum().reset_index()
        monthly_revenue.columns = ['order_year_month', 'total_revenue']
        monthly_revenue.to_csv(output_path / "monthly_revenue.csv", index=False)
        
        # 4. Top Customers by Total Spend with Churn Flag
        max_order_date = orders['order_date'].max()
        ninety_days_ago = max_order_date - pd.Timedelta(days=90)
        
        # Calculate total spend per customer
        customer_spend = completed_orders.groupby(['customer_id', 'name', 'region'])['amount'].sum().reset_index()
        customer_spend.columns = ['customer_id', 'name', 'region', 'total_spend']
        
        # Find latest completed order date per customer
        latest_order = completed_orders.groupby('customer_id')['order_date'].max().reset_index()
        latest_order.columns = ['customer_id', 'latest_order_date']
        
        # Merge spend and latest order
        top_customers = pd.merge(customer_spend, latest_order, on='customer_id', how='left')
        
        # Churn flag: no completed orders in last 90 days
        top_customers['churned'] = top_customers['latest_order_date'] < ninety_days_ago
        top_customers = top_customers.sort_values(by='total_spend', ascending=False).head(10)
        top_customers.to_csv(output_path / "top_customers.csv", index=False)
        
        # 5. Category Performance
        category_perf = completed_orders.groupby('category').agg(
            total_revenue=('amount', 'sum'),
            order_count=('order_id', 'count')
        ).reset_index()
        category_perf['average_order_value'] = category_perf['total_revenue'] / category_perf['order_count']
        category_perf.to_csv(output_path / "category_performance.csv", index=False)
        
        # 6. Regional Analysis
        regional_analysis = merged_df.groupby('region').agg(
            customer_count=('customer_id', 'nunique'),
            order_count=('order_id', 'count'),
            total_revenue=('amount', 'sum')
        ).reset_index()
        regional_analysis['avg_revenue_per_customer'] = regional_analysis['total_revenue'] / regional_analysis['customer_count']
        regional_analysis.to_csv(output_path / "regional_analysis.csv", index=False)
        
        logger.info(f"Analysis reports generated in: {output_path}")
        
    except FileNotFoundError as e:
        logger.error(f"File not found: {e}")
    except Exception as e:
        logger.error(f"An error occurred: {e}")

def main():
    parser = argparse.ArgumentParser(description="Analyze cleaned data.")
    parser.add_argument("--input", type=str, default="data/processed", help="Directory with cleaned CSVs")
    parser.add_argument("--products", type=str, default="data/raw/products.csv", help="Path to products CSV")
    parser.add_argument("--output", type=str, default="data/processed", help="Directory to save analysis CSVs")
    args = parser.parse_args()
    
    analyze_data(args.input, args.products, args.output)

if __name__ == "__main__":
    main()
