# E-Commerce Funnel & Customer Churn Analytics

An end-to-end portfolio project analyzing shopping journey conversion, customer value, retention cohorts, and churn risk. Includes reproducible synthetic data, PostgreSQL/MySQL-compatible SQL analytics, Python analysis, and an interactive Streamlit dashboard.

## Features
- Checkout funnel: product view → add to cart → checkout started → purchase, with stage conversion and drop-off.
- RFM customer scoring and business segments (Champions, Loyal, Potential Loyalists, At Risk, Hibernating).
- Monthly cohort retention heatmap.
- Churn-risk scoring using interpretable customer behavior features; optional scikit-learn model.
- Interactive filters, KPIs, charts, and downloadable result tables.
- Synthetic dataset generator—no private/customer data required.

## Quick start
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python scripts/generate_data.py
streamlit run app.py
```
Open the local URL Streamlit prints (usually http://localhost:8501).

## Data
The generator creates CSVs in `data/`:
- `customers.csv`: customer profile and acquisition channel
- `events.csv`: timestamped funnel events
- `orders.csv`: order headers and order values
- `order_items.csv`: line items / product categories

All records are synthetic and seeded for repeatability. Results are illustrative, not real company metrics.

## SQL
Run `sql/schema.sql` and load the generated CSVs into tables with matching columns. Example analytical queries are in `sql/analysis.sql`: funnel stage counts, stage-to-stage conversion, RFM, cohort retention, repeat-purchase rate, and customer churn indicators. PostgreSQL syntax is used; most queries work in MySQL 8+ with minor date-function adjustments.

## Churn definition
The dashboard uses a configurable inactivity window (default 90 days). Customers with no purchase in that window are marked inactive / at-risk according to their last purchase and behavior. This is a business heuristic, not a claim that a trained model predicts future behavior. The optional ML script demonstrates a time-aware classification workflow and should only be used when a valid historical label is available.

## Project structure
```
app.py                  Streamlit dashboard
src/analytics.py        Funnel, RFM, cohort and churn metrics
src/data_loader.py      CSV loading and validation
scripts/generate_data.py Reproducible synthetic dataset
scripts/train_churn.py  Optional baseline model example
sql/schema.sql          Relational schema
sql/analysis.sql        Business analysis queries
tests/test_analytics.py Basic unit tests
```

## Run tests
```bash
pytest
```

## Suggested business questions
1. Which checkout stage loses the largest share of shoppers?
2. Do mobile and desktop sessions convert differently?
3. Which acquisition channels bring repeat customers?
4. What share of customers are Champions versus At Risk?
5. How does retention change by acquisition month?
6. Which behavioral signals correlate with customer inactivity?

## Limitations
Synthetic data is intended for learning and portfolio demonstration. Funnel counts use event-level data and unique sessions per stage. Churn is defined by inactivity and depends on the observation date/window. Avoid data leakage when training predictive models on real historical data.

## Author
Created as a portfolio project demonstrating SQL, Python analytics, and BI dashboard development.
