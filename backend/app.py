from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
from pathlib import Path
import os
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Technical Assignment API")

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configuration
DATA_DIR = Path(os.getenv("CSV_DATA_DIR", "data/processed"))

def read_csv_to_json(file_name: str):
    """Read a CSV file and return it as a list of dicts."""
    file_path = DATA_DIR / file_name
    if not file_path.exists():
        logger.error(f"File not found: {file_path}")
        raise HTTPException(status_code=404, detail=f"Data not found: {file_name}")
    
    try:
        df = pd.read_csv(file_path)
        # Convert any NaN values to None for JSON compatibility
        return df.where(pd.notnull(df), None).to_dict(orient="records")
    except Exception as e:
        logger.error(f"Error reading {file_name}: {e}")
        raise HTTPException(status_code=500, detail=f"Error reading data: {str(e)}")

@app.get("/health")
def health_check():
    """Health check endpoint."""
    return {"status": "ok"}

@app.get("/api/revenue")
def get_revenue():
    """Get monthly revenue trend."""
    return read_csv_to_json("monthly_revenue.csv")

@app.get("/api/top-customers")
def get_top_customers():
    """Get top 10 customers by total spend."""
    return read_csv_to_json("top_customers.csv")

@app.get("/api/categories")
def get_categories():
    """Get category performance metrics."""
    return read_csv_to_json("category_performance.csv")

@app.get("/api/regions")
def get_regions():
    """Get regional KPIs."""
    return read_csv_to_json("regional_analysis.csv")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
