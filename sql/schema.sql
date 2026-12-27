CREATE TABLE IF NOT EXISTS transactions (
  transaction_id INTEGER PRIMARY KEY,
  transaction_amount REAL,
  channel TEXT,
  merchant_category TEXT,
  international_flag INTEGER,
  account_age_days INTEGER,
  transactions_last_1h INTEGER,
  device_change_flag INTEGER,
  distance_from_home_km REAL,
  fraud_label INTEGER,
  chargeback_proxy INTEGER
);
