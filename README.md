# Technical Assignment — Data Analyst + Fullstack (Project Docs)
## Quick start (local)
1. Place raw CSVs in `data/raw/`:
   - customers.csv, orders.csv, products.csv
2. Python 3.9+
   ```bash
   pip install -r backend/requirements.txt
   ```
3. Run data cleaning
   ```bash
   python clean_data.py --input data/raw --output data/processed
   ```
4. Run analysis
   ```bash
   python analyze.py --input data/processed --products data/raw/products.csv --output data/processed
   ```
5. Start backend (example with FastAPI)
   ```bash
   uvicorn backend.app:app --reload --port 8000
   ```
6. Open frontend (frontend/index.html) : Right click index.html and click Go Live.


