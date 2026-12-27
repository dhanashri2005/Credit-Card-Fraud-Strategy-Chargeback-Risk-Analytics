import argparse, json
from pathlib import Path
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import (precision_score, recall_score, f1_score, roc_auc_score,
                             confusion_matrix, average_precision_score)

TARGET = "fraud_label"
NUM = ["transaction_amount", "international_flag", "account_age_days",
       "transactions_last_1h", "device_change_flag", "distance_from_home_km"]
CAT = ["channel", "merchant_category"]

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--input", default="data/transactions.csv")
    p.add_argument("--output", default="outputs")
    args=p.parse_args()
    out=Path(args.output); out.mkdir(parents=True,exist_ok=True)
    df=pd.read_csv(args.input)
    X=df[NUM+CAT]; y=df[TARGET]
    X_train,X_test,y_train,y_test=train_test_split(X,y,test_size=.25,random_state=42,stratify=y)
    prep=ColumnTransformer([
        ("num",Pipeline([("impute",SimpleImputer(strategy="median")),("scale",StandardScaler())]),NUM),
        ("cat",Pipeline([("impute",SimpleImputer(strategy="most_frequent")),
                         ("onehot",OneHotEncoder(handle_unknown="ignore"))]),CAT)
    ])
    model=Pipeline([("prep",prep),("classifier",LogisticRegression(class_weight="balanced",max_iter=1000))])
    model.fit(X_train,y_train)
    probs=model.predict_proba(X_test)[:,1]
    metrics={"test_rows":int(len(y_test)),"fraud_rate_test":float(y_test.mean()),
             "roc_auc":float(roc_auc_score(y_test,probs)),
             "average_precision":float(average_precision_score(y_test,probs))}
    threshold_rows=[]
    for t in [.10,.20,.30,.40,.50,.60,.70]:
        pred=(probs>=t).astype(int)
        tn,fp,fn,tp=confusion_matrix(y_test,pred,labels=[0,1]).ravel()
        threshold_rows.append({"threshold":t,"precision":precision_score(y_test,pred,zero_division=0),
          "recall":recall_score(y_test,pred,zero_division=0),"f1":f1_score(y_test,pred,zero_division=0),
          "false_positive_rate":fp/(fp+tn) if fp+tn else 0,"true_positives":int(tp),
          "false_positives":int(fp),"false_negatives":int(fn),"true_negatives":int(tn)})
    thresholds=pd.DataFrame(threshold_rows)
    thresholds.to_csv(out/"threshold_comparison.csv",index=False)
    metrics["metrics_at_0_50"]=threshold_rows[4]
    (out/"model_metrics.json").write_text(json.dumps(metrics,indent=2))
    scored=X_test.copy()
    scored["actual_fraud_label"]=y_test.to_numpy()
    scored["fraud_probability"]=probs
    scored["risk_tier"]=pd.cut(probs,bins=[-0.001,.10,.30,.60,1.001],
                               labels=["LOW","MEDIUM","HIGH","CRITICAL"])
    scored["chargeback_proxy"]=df.loc[X_test.index,"chargeback_proxy"].to_numpy()
    scored.to_csv(out/"scored_transactions.csv",index=False)
    kpis=pd.DataFrame([{
      "test_transaction_count":len(scored),
      "fraud_rate":scored.actual_fraud_label.mean(),
      "fraud_exposure_amount":scored.loc[scored.actual_fraud_label==1,"transaction_amount"].sum(),
      "high_critical_volume":scored.risk_tier.isin(["HIGH","CRITICAL"]).sum(),
      "high_critical_amount":scored.loc[scored.risk_tier.isin(["HIGH","CRITICAL"]),"transaction_amount"].sum(),
      "chargeback_proxy_rate":scored.chargeback_proxy.mean(),
      "avg_transaction_amount":scored.transaction_amount.mean()
    }])
    kpis.to_csv(out/"kpi_summary.csv",index=False)
    print(json.dumps(metrics,indent=2))
    print(f"Exports saved in {out}")

if __name__=="__main__": main()
