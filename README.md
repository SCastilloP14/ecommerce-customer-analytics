# E-Commerce Customer Analytics

SQL and Python-driven business intelligence report: customer segmentation (RFM), lifetime value modeling, cohort retention analysis, and revenue attribution across product categories and geographic regions.

---

## Business Problem

An e-commerce platform needs data-driven answers to three strategic questions:

1. **Who are our most valuable customers** — and how do we keep them?
2. **Which categories and regions drive revenue** — and where is growth underserved?
3. **Are we retaining customers over time** — or living on one-time buyers?

This analysis translates raw transaction data into prioritized, executive-ready recommendations.

---

## Key Findings *(update after running the notebook)*

| Finding | Metric | Insight |
|---------|--------|---------|
| Customer Segments | TBD | Champions are ~X% of customers but drive Y% of revenue |
| Top Revenue Driver | TBD | [Category] accounts for X% of total GMV |
| Month-1 Retention | TBD | X% of new customers place a second order within 30 days |
| Geographic Concentration | TBD | SP + RJ = X% of total revenue |
| Avg Customer LTV | TBD | High-value segment LTV is Xх above average |

---

## Technologies

| Technology | Purpose |
|------------|---------|
| **Python 3.9+** | Orchestration, CLV modeling, statistical analysis |
| **SQLite** | Embedded analytical query engine |
| **SQL** — CTEs, window functions, subqueries | RFM scoring, cohort math, revenue attribution |
| **pandas** | DataFrame transformations and segment profiling |
| **plotly** | Interactive business visualizations |
| **seaborn / matplotlib** | Cohort heatmap |
| **Jupyter Notebook** | Reproducible, shareable analysis environment |

---

## Project Structure

```
ecommerce-customer-analytics/
├── data/
│   ├── raw/                         # CSV source files (git-ignored; generate locally)
│   │   ├── customers.csv
│   │   ├── orders.csv
│   │   ├── order_items.csv
│   │   ├── products.csv
│   │   └── sellers.csv
│   ├── generate_data.py             # Synthetic data generator
│   └── ecommerce_analytics.db       # SQLite database (auto-created by notebook)
├── ecommerce_business_analytics.ipynb
├── requirements.txt
├── .gitignore
└── README.md
```

---

## Setup

### 1 — Clone and create a virtual environment

```bash
git clone <repo-url>
cd ecommerce-customer-analytics

python -m venv venv
# macOS / Linux
source venv/bin/activate
# Windows
venv\Scripts\activate
```

### 2 — Install dependencies

```bash
pip install -r requirements.txt
```

### 3 — Generate synthetic data

```bash
python data/generate_data.py
```

This writes five CSV files to `data/raw/` (~5 000 customers, ~8 000+ orders, 3-year span).

### 4 — Run the notebook

```bash
jupyter notebook ecommerce_business_analytics.ipynb
```

Run all cells top-to-bottom (`Kernel → Restart & Run All`). The notebook will:
- Load CSVs into pandas
- Build and populate the SQLite database
- Execute all SQL queries
- Render interactive visualizations
- Output business insights

---

## SQL Patterns Demonstrated

| Pattern | Used in |
|---------|---------|
| Multi-level CTEs | RFM scoring, cohort analysis |
| `NTILE()` window function | Customer quintile scoring |
| `SUM() OVER ()` (running totals) | Revenue percentage share |
| `JULIANDAY()` date arithmetic | Recency calculation |
| `STRFTIME()` period extraction | Cohort month grouping |
| Correlated subqueries | Reference date lookup |
| Self-join / period differencing | Cohort period number |

---

## Analysis Sections

| # | Section | Key Output |
|---|---------|------------|
| 1 | Business Context | Objectives, dataset overview |
| 2 | Data Preparation | SQLite schema, quality checks |
| 3 | SQL Analytics | RFM segments, category revenue, cohorts, geography |
| 4 | Python Analytics | CLV per segment, correlation matrix, segment profiles |
| 5 | Visualizations | 5 executive-ready charts |
| 6 | Insights & Recommendations | Prioritized initiatives with data backing |
