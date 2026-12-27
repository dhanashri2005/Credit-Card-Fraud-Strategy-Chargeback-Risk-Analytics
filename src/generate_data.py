import argparse
from pathlib import Path
import numpy as np
import pandas as pd

def generate(rows: int, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    amount = np.clip(rng.lognormal(mean=3.25, sigma=1.0, size=rows), 1, 2500).round(2)
    channel = rng.choice(["POS", "ECOMMERCE", "ATM", "CONTACTLESS"], rows, p=[.42,.34,.08,.16])
    merchant = rng.choice(["GROCERY", "TRAVEL", "ELECTRONICS", "FUEL", "DINING", "GENERAL"], rows)
    international = rng.binomial(1, .075, rows)
    account_age_days = rng.integers(1, 4000, rows)
    txns_last_1h = np.maximum(0, rng.poisson(1.1, rows) + (rng.random(rows) < .035) * rng.integers(3, 12, rows)
    device_change = rng.binomial(1, .06, rows)
    distance_km = np.clip(rng.gamma(1.6, 45, rows), 0, 1500).round(1)
    # Synthetic risk signal. This is not calibrated to real-world fraud rates.
    logit = (-5.1 + .0012 * amount + .42 * international + .28 * (channel == "ECOMMERCE")
             + .23 * (merchant == "ELECTRONICS") + .36 * (account_age_days < 30)
             + .31 * (txns_last_1h >= 5) + .52 * device_change + .0011 * distance_km)
    prob = 1 / (1 + np.exp(-logit))
    fraud = rng.binomial(1, np.clip(prob, .002, .65))
    chargeback_proxy = np.where(fraud == 1, rng.binomial(1, .72, rows),
                                rng.binomial(1, .002, rows))
    return pd.DataFrame({
        "transaction_id": np.arange(1, rows + 1),
        "transaction_amount": amount,
        "channel": channel,
        "merchant_category": merchant,
        "international_flag": international,
        "account_age_days": account_age_days,
        "transactions_last_1h": txns_last_1h,
        "device_change_flag": device_change,
        "distance_from_home_km": distance_km,
        "fraud_label": fraud,
        "chargeback_proxy": chargeback_proxy
    })

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--rows", type=int, default=284000)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--output", default="data/transactions.csv")
    a = p.parse_args()
    out = Path(a.output); out.parent.mkdir(parents=True, exist_ok=True)
    df = generate(a.rows, a.seed)
    df.to_csv(out, index=False)
    print(f"Saved {len(df):,} synthetic transactions to {out}")
    print(f"Synthetic fraud rate: {df.fraud_label.mean():.3%}")
