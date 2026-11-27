import numpy as np
from sklearn.ensemble import IsolationForest

class AnomalyDetector:

    def __init__(self):
        self.model = IsolationForest(
            n_estimators=200,
            contamination=0.05,
            random_state=42,
            n_jobs=-1
        )

        self.is_trained = False

    def train(self, data):

        data = np.asarray(data, dtype=float)

        if data.ndim != 2 or data.shape[1] != 4:
            raise ValueError(
                "Training data must contain exactly 4 features."
            )

        if len(data) < 10:
            raise ValueError(
                "At least 10 training records are required."
            )

        if not np.isfinite(data).all():
            raise ValueError(
                "Training data contains invalid values."
            )

        self.model.fit(data)
        self.is_trained = True

    def predict_details(self, data):

        if not self.is_trained:
            raise RuntimeError("Model has not been trained.")

        data = np.asarray(data, dtype=float)

        if data.ndim == 1:
            data = data.reshape(1, -1)

        if data.ndim != 2 or data.shape[1] != 4:
            raise ValueError(
                "Prediction data must contain exactly 4 features."
            )

        if not np.isfinite(data).all():
            raise ValueError(
                "Prediction data contains invalid values."
            )

        prediction = self.model.predict(data)
        raw_score = self.model.decision_function(data)

        results = []

        for label, score in zip(prediction, raw_score):

            status = (
                "Anomaly Detected"
                if label == -1
                else "Normal"
            )

            results.append({
                "prediction": status,
                "anomaly_score": round(float(-score), 4),
                "decision_score": round(float(score), 4)
            })

        return results[0] if len(results) == 1 else results

    def predict(self, data):

        details = self.predict_details(data)

        if isinstance(details, list):
            return [
                item["prediction"] for item in details
            ]

        return details["prediction"]