import numpy as np
import joblib

# Load trained model
detector = joblib.load("ml/models/anomaly_model.pkl")

# Sample system metrics
data = np.array([
    [10, 30, 20, 100],
    [95, 90, 98, 900]
])

# Predict anomalies
for row in data:
    result = detector.predict([row])

    if result[0] == -1:
        print("Anomaly Detected")
    else:
        print("Normal")
