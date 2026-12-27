# Power BI Dashboard Guide

## Import
Use **Get Data → Text/CSV** and load:
- `outputs/scored_transactions.csv`
- `outputs/kpi_summary.csv`

## Suggested report pages
### 1. Portfolio Overview
- Cards: transaction count, fraud rate, fraud exposure amount, chargeback proxy rate
- Line chart: transaction volume by risk tier (use transaction ID as a proxy only; a real dataset needs timestamps)
- Bar chart: fraud exposure by merchant category
- Donut: transactions by risk tier

### 2. Risk & Policy
- Threshold comparison table from `outputs/threshold_comparison.csv`
- Scatter/line visual: threshold vs recall and precision
- Bar chart: false-positive rate by threshold
- Slicers: channel, merchant category, risk tier

### 3. Fraud & Chargeback Exposure
- Bar chart: chargeback proxy rate by merchant category
- Matrix: channel × risk tier with transaction count and amount
- High/critical risk transaction table with probability, amount, channel, and merchant category

## DAX measures
```DAX
Transaction Count = COUNTROWS('scored_transactions')

Fraud Count =
CALCULATE(COUNTROWS('scored_transactions'),
          'scored_transactions'[actual_fraud_label] = 1)

Fraud Rate = DIVIDE([Fraud Count], [Transaction Count], 0)

Fraud Exposure =
CALCULATE(SUM('scored_transactions'[transaction_amount]),
          'scored_transactions'[actual_fraud_label] = 1)

High Critical Count =
CALCULATE(COUNTROWS('scored_transactions'),
          'scored_transactions'[risk_tier] IN {"HIGH", "CRITICAL"})
```

Rename imported table to `scored_transactions` before using these measures.
