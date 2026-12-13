# E-Commerce Funnel & Customer Churn Analysis

<p align="center">
  <strong>End-to-end customer journey, retention, and churn analytics using Python, SQL, and Streamlit</strong>
</p>

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.10%2B-blue?logo=python" />
  <img alt="Streamlit" src="https://img.shields.io/badge/App-Streamlit-red?logo=streamlit" />
  <img alt="SQL" src="https://img.shields.io/badge/Analytics-SQL-4479A1?logo=postgresql" />
  <img alt="Status" src="https://img.shields.io/badge/Project-Portfolio%20Demo-brightgreen" />
</p>

## Overview

This portfolio project explores how customers move through an e-commerce purchase journey, where conversion is lost, which customers generate value, and which customers may be becoming inactive. It combines a reproducible synthetic dataset, reusable Python analytics, SQL business queries, an optional machine-learning demonstration, and an interactive Streamlit dashboard.

> **Data note:** This project uses generated sample data, not real customer records. Metrics are illustrative and should not be interpreted as results from a real store.

## Dashboard highlights

- **Conversion funnel:** Product view → Add to cart → Checkout started → Purchase, with stage conversion and drop-off metrics.
- **Customer segmentation:** RFM (Recency, Frequency, Monetary) analysis and business segments such as Champions, Loyal, Potential Loyalists, At Risk, and Hibernating.
- **Retention analysis:** Monthly customer cohorts and a retention heatmap.
- **Churn / inactivity indicators:** Customer status based on a configurable purchase-inactivity window.
- **Channel performance:** Revenue and repeat-customer comparisons across acquisition channels.
- **Interactive exploration:** Dashboard filters, KPI summaries, visualizations, and downloadable analysis tables.

## Technology stack

| Area | Tools |
|---|---|
| Data generation and processing | Python, Pandas, NumPy |
| Business analysis | SQL, Python |
| Dashboard and visualization | Streamlit, Plotly |
| Optional baseline ML demo | scikit-learn |
| Testing | pytest |

## Repository structure

```text
.
├── app.py                     # Streamlit dashboard entry point
├── requirements.txt           # Python dependencies
├── DEPLOY.md                  # Deployment instructions
├── data/
│   └── .gitkeep               # Generated CSVs are not committed
├── src/
│   ├── __init__.py
│   ├── data_loader.py         # CSV loading and validation
│   └── analytics.py           # Funnel, RFM, cohort, and churn analytics
├── scripts/
│   ├── generate_data.py       # Reproducible synthetic data generator
│   └── train_churn.py         # Optional baseline ML example
├── sql/
│   ├── schema.sql             # Relational table definitions
│   └── analysis.sql           # Funnel, RFM, cohort, and churn queries
└── tests/
    └── test_analytics.py      # Analytics unit tests
```

## Run locally

### 1. Clone the repository

```bash
git clone https://github.com/tnikithakl77/end-to-end_E-Commerce-Funnel.git
cd end-to-end_E-Commerce-Funnel
```

### 2. Create and activate a virtual environment

**Windows (PowerShell):**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**macOS / Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Generate the sample data

```bash
python scripts/generate_data.py
```

The generator creates the CSV files in `data/`. The dashboard can also generate sample data automatically when those files are absent in its supported deployment setup.

### 5. Launch the dashboard

```bash
streamlit run app.py
```

Open the local address shown in the terminal, typically `http://localhost:8501`.

## Dataset

The generator creates four related CSV files:

| File | Description |
|---|---|
| `customers.csv` | Customer profile and acquisition-channel information |
| `events.csv` | Timestamped customer funnel events |
| `orders.csv` | Order records and order values |
| `order_items.csv` | Order line items and product categories |

Data generation is seeded to make the sample dataset reproducible. Generated CSVs are excluded from version control so the repository stays lightweight and avoids committing unnecessary data files.

## SQL analysis

Use `sql/schema.sql` to create the relational tables, then load the generated CSV data into the corresponding tables. `sql/analysis.sql` contains example queries for:

- Funnel stage totals and conversion rates
- Customer RFM scoring and segmentation
- Monthly cohort retention
- Purchase inactivity and churn indicators
- Revenue and repeat-customer performance by acquisition channel

The SQL is primarily written for PostgreSQL. Most queries are adaptable to MySQL 8+, though date and interval syntax may need small changes.

## Churn methodology and interpretation

The dashboard's churn indicator is a **rule-based inactivity heuristic**, not a validated prediction of future churn. The inactivity window is configurable (90 days by default); customers without a recent purchase are classified based on their purchase recency and behavior.

`scripts/train_churn.py` is an optional baseline ML demonstration. A predictive model should only be trained and evaluated with reliable historical churn labels and time-aware train/test separation. Avoid data leakage when preparing real-world datasets.

## Run tests

```bash
pytest
```

## Deploy on Streamlit Community Cloud

1. Push the repository to GitHub.
2. Sign in at [Streamlit Community Cloud](https://share.streamlit.io/).
3. Select **Create app** / **Deploy an app** and choose this repository.
4. Set the branch to `main` and the main file path to `app.py`.
5. Click **Deploy** and wait for the app to build.

For additional deployment notes and troubleshooting, see [`DEPLOY.md`](DEPLOY.md).

## Business questions explored

- At which step does the purchase funnel lose the most potential customers?
- How do conversion and drop-off vary across the customer journey?
- Which customer groups have the strongest purchase value and frequency?
- How does retention change across acquisition-month cohorts?
- Which acquisition channels attract repeat purchasers?
- Which customers have become inactive under the selected churn window?

## Limitations

- Synthetic data is for demonstration and learning; it does not represent actual e-commerce performance.
- Funnel calculations depend on event definitions and session-level counting.
- Inactivity is a proxy for churn; the selected time window and observation date affect the results.
- Predictive churn modeling requires suitable labels, careful feature engineering, and leakage-aware validation.

## Author

**Portfolio project by Nikitha** — demonstrating practical skills in data analytics, SQL querying, Python data processing, customer segmentation, and dashboard development.

## License

No license has been specified yet. If you plan to allow reuse or contributions, add an open-source license file and select a license appropriate for your project.
