from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from config import MODEL_DIR, DEMO_PATH, SENSORS
from incursion.features import load_sensor_csv, hourly_features

class ReplayEngine:
    def __init__(self):
        self._models_cache = None
        self.reset()

    def reset(self):
        self.df = None
        self.cursor = 0
        self.paused = False
        self.pending = None
        self.acknowledged_warning = False
        self.last_hour = None
        self.warning_streak = 0
        self.failure_streak = 0
        self.alert_history = []
        self.last_result = None
        self.mode = "idle"
        self.source_name = ""
        self.loaded_path = DEMO_PATH
        self.features = None
        self._evaluation_cache = {}

    def models(self):
        p = MODEL_DIR / "incursion_models.joblib"
        if not p.exists():
            raise RuntimeError("Models are not trained. Run: python train_model.py")
        if self._models_cache is None:
            self._models_cache = joblib.load(p)
        return self._models_cache

    def load(self, path=DEMO_PATH, source_name="demo_chronological.csv"):
        self.reset()
        self.loaded_path = Path(path)
        self.df = load_sensor_csv(path)
        self.source_name = source_name
        self.mode = "preparing"
        self._prepare_evaluations()
        self.mode = "ready"
        return len(self.df)

    def _prepare_evaluations(self):
        """Precompute hour-level model outputs once; playback only reveals them chronologically."""
        self.features = hourly_features(self.df)
        features = self.features.dropna(how="all")
        if features.empty:
            raise ValueError("Not enough valid sensor data to create hourly features.")
        models = self.models()
        warning_scores = models["early_warning"].predict_proba(features)[:, 1]
        failure_scores = models["failure_condition"].predict_proba(features)[:, 1]
        for i, hour in enumerate(features.index):
            prior = features.iloc[max(0, i - 24):i]
            evidence = []
            if len(prior) >= 3:
                current = features.iloc[i]
                for sensor in SENSORS:
                    col = f"{sensor}_mean"
                    if col not in features.columns:
                        continue
                    vals = prior[col].dropna()
                    value = current.get(col, np.nan)
                    if len(vals) >= 3 and pd.notna(value):
                        median = float(vals.median())
                        spread = float(vals.std() or 0)
                        delta = float(value - median)
                        scale = max(spread, abs(median) * 0.05, 0.05)
                        z = delta / scale
                        if abs(z) >= 1.2:
                            evidence.append({
                                "sensor": sensor,
                                "current": round(float(value), 3),
                                "recent_median": round(median, 3),
                                "direction": "higher" if delta > 0 else "lower",
                                "deviation": round(z, 2)
                            })
            evidence.sort(key=lambda item: abs(item["deviation"]), reverse=True)
            self._evaluation_cache[pd.Timestamp(hour)] = {
                "timestamp": str(hour),
                "warning_score": round(float(warning_scores[i]), 4),
                "failure_score": round(float(failure_scores[i]), 4),
                "evidence": evidence[:6]
            }

    def _evaluate_hour(self, chunk=None):
        if self.cursor <= 0:
            return None
        current_bucket = self.df.iloc[self.cursor - 1].timestamp.floor("h")
        eligible = [h for h in self._evaluation_cache if h < current_bucket]
        if not eligible:
            return None
        hour = max(eligible)
        if self.last_hour is not None and hour <= self.last_hour:
            return None
        self.last_hour = hour
        result = dict(self._evaluation_cache[hour])
        warning = result["warning_score"]
        failure = result["failure_score"]
        self.warning_streak = self.warning_streak + 1 if warning >= 0.35 else 0
        self.failure_streak = self.failure_streak + 1 if failure >= 0.50 else 0
        result["warning_streak"] = self.warning_streak
        result["failure_streak"] = self.failure_streak
        self.last_result = result

        if self.failure_streak == 1:
            self.pending = {
                "type": "failure",
                "timestamp": result["timestamp"],
                "score": failure,
                "evidence": result["evidence"],
                "message": "Sensor behaviour resembles the model's learned reported-event conditions.",
                "note": "This is a model-detected failure-like condition, not independent confirmation of physical failure."
            }
            self.paused = True
            self.mode = "failure_alert"
        elif self.warning_streak >= 2 and not self.acknowledged_warning:
            self.pending = {
                "type": "warning",
                "timestamp": result["timestamp"],
                "score": warning,
                "evidence": result["evidence"],
                "message": "The combined sensor pattern resembles historical pre-event periods. Arrange an inspection and assess operating procedures.",
                "note": "Experimental next-48-hour risk indicator; not a calibrated probability or guaranteed forecast."
            }
            self.paused = True
            self.mode = "warning_alert"
        return result

    def step(self, batch_size=60):
        if self.df is None:
            raise RuntimeError("Load a CSV before starting replay.")
        if self.paused:
            return {"paused": True, "alert": self.pending, "cursor": self.cursor, "total": len(self.df), "mode": self.mode}
        if self.cursor >= len(self.df):
            self.mode = "complete"
            return self.status()
        limit = max(1, min(int(batch_size), 1000))
        evaluation = None
        processed = 0
        while self.cursor < len(self.df) and processed < limit:
            previous_hour = self.df.iloc[self.cursor - 1].timestamp.floor("h") if self.cursor > 0 else None
            self.cursor += 1
            processed += 1
            current_hour = self.df.iloc[self.cursor - 1].timestamp.floor("h")
            crossed = previous_hour is not None and current_hour > previous_hour
            at_end = self.cursor == len(self.df)
            if crossed or at_end:
                evaluation = self._evaluate_hour()
                if self.paused:
                    break
        if not self.paused:
            self.mode = "running" if self.cursor < len(self.df) else "complete"
        latest = self.df.iloc[self.cursor - 1].to_dict()
        latest["timestamp"] = str(self.df.iloc[self.cursor - 1].timestamp)
        return {
            "paused": self.paused,
            "alert": self.pending,
            "cursor": self.cursor,
            "total": len(self.df),
            "latest": latest,
            "evaluation": evaluation,
            "mode": self.mode,
            "history": self.alert_history
        }

    def decide(self, action):
        if not self.pending:
            return self.status()
        old = self.pending.copy()
        old["operator_action"] = action
        self.alert_history.append(old)
        if old["type"] == "warning" and action == "continue":
            self.acknowledged_warning = True
            self.pending = None
            self.paused = False
            self.mode = "running"
        elif old["type"] == "failure" and action == "stop":
            self.pending = None
            self.paused = True
            self.mode = "failure_acknowledged"
        else:
            # Both warning maintenance action and failure acknowledgement can resume
            # historical replay, allowing inspection of the post-event sensor record.
            self.pending = None
            self.paused = False
            self.mode = "running"
        return self.status()

    def status(self):
        return {
            "cursor": self.cursor,
            "total": len(self.df) if self.df is not None else 0,
            "paused": self.paused,
            "alert": self.pending,
            "mode": self.mode,
            "source": self.source_name,
            "last_result": self.last_result,
            "history": self.alert_history
        }

engine = ReplayEngine()
