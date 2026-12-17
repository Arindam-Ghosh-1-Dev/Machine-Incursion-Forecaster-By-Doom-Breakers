"""Train experimental 48-hour warning and current-event classifiers.
Labels come from broad company-reported intervals, not exact failure onset.
Only four independent events exist; metrics are in-sample diagnostics, not validation.
"""
import json
import numpy as np
import pandas as pd
import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.metrics import average_precision_score
from config import RAW_PATH, EVENTS_PATH, MODEL_DIR
from incursion.features import load_sensor_csv, hourly_features

HORIZON_HOURS=48
BUFFER_DAYS=7

def make_model():
    return Pipeline([("imputer",SimpleImputer(strategy="median",add_indicator=True)),
      ("forest",RandomForestClassifier(n_estimators=250,min_samples_leaf=3,class_weight="balanced_subsample",max_features="sqrt",random_state=42,n_jobs=-1))])

def main():
    if not RAW_PATH.exists(): raise FileNotFoundError(f"Full MetroPT-3 CSV not found: {RAW_PATH}")
    raw=load_sensor_csv(RAW_PATH)
    X=hourly_features(raw)
    events=pd.read_csv(EVENTS_PATH,parse_dates=["reported_start","reported_end"] )
    y_future=pd.Series(0,index=X.index,dtype="int8")
    y_now=pd.Series(0,index=X.index,dtype="int8")
    excluded=pd.Series(False,index=X.index)
    for e in events.itertuples():
        start,end=e.reported_start,e.reported_end
        y_future.loc[(X.index < start)&(X.index >= start-pd.Timedelta(hours=HORIZON_HOURS))]=1
        y_now.loc[(X.index >= start)&(X.index <= end)]=1
        excluded |= (X.index >= start-pd.Timedelta(days=BUFFER_DAYS)) & (X.index <= end)
    # Warning model: negatives exclude ambiguous 7-day run-up and event windows.
    eligible_future=(~excluded)|(y_future==1)
    # Current-failure model: train on reported intervals vs periods outside ambiguity buffer.
    eligible_now=~excluded | (y_now==1)
    models={}
    for name,y,mask in [("early_warning",y_future,eligible_future),("failure_condition",y_now,eligible_now)]:
        xx=X.loc[mask].copy(); yy=y.loc[mask]
        if yy.sum()<5 or (yy==0).sum()<50: raise RuntimeError(f"Not enough labels for {name}: positive={int(yy.sum())}, negative={int((yy==0).sum())}")
        model=make_model(); model.fit(xx,yy)
        pred=model.predict_proba(xx)[:,1]
        models[name]=model
        print(f"{name}: rows={len(xx):,}, positive_hours={int(yy.sum())}, in-sample AP={average_precision_score(yy,pred):.3f}")
    joblib.dump(models,MODEL_DIR/"incursion_models.joblib")
    metadata={"feature_frequency":"hourly","warning_horizon_hours":48,"reported_event_count":len(events),"training_hours":len(X),"features":len(X.columns),"warning":"Experimental research prototype. Four broad reported events only. In-sample metrics are not evidence of future predictive performance.","label_caveat":"Reported intervals are maintenance/failure annotations, not verified physical failure onset."}
    (MODEL_DIR/"metadata.json").write_text(json.dumps(metadata,indent=2),encoding="utf-8")
    print("Saved models to",MODEL_DIR)
if __name__=="__main__": main()
