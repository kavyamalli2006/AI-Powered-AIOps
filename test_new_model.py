import joblib
import numpy as np

model = joblib.load(
    "ml/models/anomaly_model.pkl"
)

# Normal system metrics
normal = np.array([[25, 40, 35, 120]])

# Abnormal system metrics
abnormal = np.array([[95, 95, 98, 900]])

print("NORMAL SYSTEM TEST")
print(model.predict_details(normal))

print("\nANOMALY SYSTEM TEST")
print(model.predict_details(abnormal))
