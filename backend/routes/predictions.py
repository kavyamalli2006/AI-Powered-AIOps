
from fastapi import APIRouter
from pydantic import BaseModel
import joblib
import numpy as np

router = APIRouter()

# Load trained ML model
detector = joblib.load("ml/models/anomaly_model.pkl")

# Input metrics format
class SystemMetrics(BaseModel):
    cpu_usage: float
    memory_usage: float
    disk_usage: float
    network_sent_mb: float

# Prediction API
@router.post("/predict")
def predict_anomaly(metrics: SystemMetrics):

    data = np.array([[
        metrics.cpu_usage,
        metrics.memory_usage,
        metrics.disk_usage,
        metrics.network_sent_mb
    ]])

    result = detector.predict(data)

    prediction = (
        "Anomaly Detected"
        if result[0] == -1
        else "Normal"
    )

    return {
        "prediction": prediction,
        "metrics": metrics.model_dump()
    }