import numpy as np
import pandas as pd
from config import ANALOGUE, DIGITAL, SENSORS

def load_sensor_csv(path):
    df = pd.read_csv(path)
    missing = [c for c in ["timestamp"] + SENSORS if c not in df.columns]
    if missing: raise ValueError("CSV is missing required columns: " + ", ".join(missing))
    df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
    for c in SENSORS: df[c] = pd.to_numeric(df[c], errors="coerce")
    df = df.dropna(subset=["timestamp"]).sort_values("timestamp").drop_duplicates("timestamp")
    if df.empty: raise ValueError("CSV contains no usable timestamped sensor rows.")
    return df.reset_index(drop=True)

def hourly_features(raw):
    indexed = raw.set_index("timestamp")[SENSORS].sort_index()
    agg = {c:["mean","std"] for c in ANALOGUE}
    agg.update({c:["mean"] for c in DIGITAL})
    h = indexed.resample("1h").agg(agg)
    h.columns = [f"{a}_{b}" for a,b in h.columns]
    h = h.dropna(thresh=max(5, int(len(h.columns)*.60)))
    # Do not bridge long data gaps; only interpolate a maximum of two missing hours.
    h = h.interpolate(limit=2, limit_area="inside")
    base=list(h.columns)
    for c in base:
        h[f"{c}_mean6h"] = h[c].rolling(6,min_periods=3).mean()
        h[f"{c}_std6h"] = h[c].rolling(6,min_periods=3).std()
        h[f"{c}_change6h"] = h[c].rolling(6,min_periods=3).mean() - h[c].shift(6).rolling(6,min_periods=3).mean()
        h[f"{c}_mean24h"] = h[c].rolling(24,min_periods=12).mean()
        h[f"{c}_change24h"] = h[c].rolling(24,min_periods=12).mean() - h[c].shift(24).rolling(24,min_periods=12).mean()
    return h.replace([np.inf,-np.inf],np.nan)
