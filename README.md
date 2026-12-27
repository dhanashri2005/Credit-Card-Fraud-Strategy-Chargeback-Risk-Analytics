# Credit Card Fraud Strategy & Chargeback Risk Analytics
**SQL | Python | Machine Learning | Power BI**

An end-to-end portfolio project that simulates card transaction data, investigates fraud and chargeback risk, trains a fraud classification model, and builds a Power BI-ready KPI dataset.

> **Data transparency:** This repository uses generated synthetic transactions—not real bank/customer data. The dataset generator creates 284,000 records by default. Metrics in the resume should be reported only after running the project and verifying the output; do not present synthetic-data results as production banking results.

## Business problem
Card issuers need to reduce fraud and chargeback losses while avoiding unnecessary declines of legitimate transactions. This project explores risk patterns and evaluates a decision threshold using a synthetic dataset.

## Project workflow
1. Generate 284K synthetic card transactions with fraud labels, transaction amount, channel, merchant category, geography, account tenure, and velocity features.
2. Load the data into SQLite and run SQL risk-segmentation queries.
3. Perform exploratory analysis and feature engineering in Python.
4. Train and evaluate a classification model using a stratified train/test split.
5. Compare thresholds using recall, precision, false-positive rate, and estimated fraud-loss capture.
6. Export KPI tables and scored transactions for Power BI.

## Repository structure
```text
credit_card_fraud_risk_analytics/
├── data/                 # Generated CSV (created by script; not committed by default)
├── sql/
│   ├── schema.sql
│   └── risk_analysis.sql
├── src/
│   ├── generate_data.py
│   └── fraud_analysis.py
├── powerbi/
│   └── dashboard_guide.md
├── outputs/              # Model scores and KPI exports
├── requirements.txt
└── README.md
```

## Run locally
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt

python src/generate_data.py --rows 284000 --output data/transactions.csv
python src/fraud_analysis.py --input data/transactions.csv --output outputs
```

The analysis script writes:
- `model_metrics.json` — test-set metrics
- `threshold_comparison.csv` — performance at candidate risk thresholds
- `scored_transactions.csv` — test transactions with fraud probabilities and risk tiers
- `kpi_summary.csv` — summary measures suitable for Power BI

## SQL analysis
Open `sql/schema.sql` and `sql/risk_analysis.sql`. To run them against the generated CSV:
```bash
python -c "import pandas as pd, sqlite3; c=sqlite3.connect('data/fraud.db'); pd.read_csv('data/transactions.csv').to_sql('transactions',c,index=False); c.executescript(open('sql/risk_analysis.sql').read()); print(pd.read_sql('SELECT * FROM risk_segment_summary',c))"
```

## Power BI dashboard
Follow `powerbi/dashboard_guide.md` to import `outputs/scored_transactions.csv` and `outputs/kpi_summary.csv`, then create cards and visuals for:
- Fraud rate and estimated fraud exposure
- Approval / decline proxy by risk tier
- Fraud recall and precision at selected threshold
- Chargeback-risk exposure by merchant category and channel
- Transaction volume and average ticket size

## Modeling and limitations
- The data is synthetic and intentionally contains patterns for demonstration.
- Random train/test split is used for a simple portfolio baseline; a real deployment should use time-based validation and monitor drift.
- The model is for decision support, not a production authorization system.
- Thresholds require business validation: higher recall can increase false positives and customer friction.
- “Chargeback” is represented by a synthetic label/proxy; it is not a real network chargeback outcome.

## Suggested resume wording (after running and verifying)
“Built a SQL/Python fraud-risk analytics project on 284K synthetic card transactions; evaluated classification thresholds using recall, precision, and false-positive rate, and created Power BI-ready KPI exports for fraud exposure and risk-tier analysis.”

If your actual test results support it, add the exact recall/precision values from `outputs/model_metrics.json`. Do not claim 90%+ recall unless the generated results show that—and clearly describe the data as synthetic in interviews.
