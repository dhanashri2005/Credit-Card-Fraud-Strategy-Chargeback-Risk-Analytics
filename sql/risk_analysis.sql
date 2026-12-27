-- 1. Fraud rate, volume, and exposure by channel
SELECT channel,
       COUNT(*) AS transaction_count,
       ROUND(AVG(fraud_label) * 100, 2) AS fraud_rate_pct,
       ROUND(SUM(CASE WHEN fraud_label = 1 THEN transaction_amount ELSE 0 END), 2)
         AS fraud_exposure
FROM transactions
GROUP BY channel
ORDER BY fraud_exposure DESC;

-- 2. Risk segmentation using transparent rule-based flags
SELECT
  CASE
    WHEN transactions_last_1h >= 5 OR device_change_flag = 1
      OR (international_flag = 1 AND transaction_amount >= 500) THEN 'HIGH'
    WHEN account_age_days < 30 OR channel = 'ECOMMERCE'
      OR transaction_amount >= 800 THEN 'MEDIUM'
    ELSE 'LOW'
  END AS risk_segment,
  COUNT(*) AS transaction_count,
  ROUND(AVG(fraud_label) * 100, 2) AS fraud_rate_pct,
  ROUND(SUM(transaction_amount), 2) AS total_spend,
  ROUND(SUM(CASE WHEN fraud_label = 1 THEN transaction_amount ELSE 0 END), 2)
    AS fraud_exposure
FROM transactions
GROUP BY risk_segment
ORDER BY fraud_exposure DESC;

-- 3. Merchant-category chargeback proxy analysis
SELECT merchant_category,
       COUNT(*) AS transaction_count,
       ROUND(AVG(chargeback_proxy) * 100, 2) AS chargeback_proxy_rate_pct,
       ROUND(SUM(CASE WHEN chargeback_proxy = 1 THEN transaction_amount ELSE 0 END), 2)
         AS chargeback_proxy_exposure
FROM transactions
GROUP BY merchant_category
ORDER BY chargeback_proxy_exposure DESC;

-- 4. Velocity pattern check
SELECT transactions_last_1h,
       COUNT(*) AS transaction_count,
       ROUND(AVG(fraud_label) * 100, 2) AS fraud_rate_pct
FROM transactions
GROUP BY transactions_last_1h
ORDER BY transactions_last_1h DESC;
