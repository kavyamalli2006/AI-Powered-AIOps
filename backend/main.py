from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import joblib

from backend.routes.metrics import router as metrics_router
from backend.routes.alerts import router as alerts_router
from backend.database.db import save_alert

app = FastAPI(
    title="AI-Powered AIOps",
    description="Intelligent Server Monitoring Platform",
    version="2.0.0"
)

app.include_router(metrics_router)
app.include_router(alerts_router)

BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_PATH = BASE_DIR / "ml" / "models" / "anomaly_model.pkl"

detector = joblib.load(MODEL_PATH)

class MetricsInput(BaseModel):
    cpu_usage: float = Field(ge=0, le=100)
    memory_usage: float = Field(ge=0, le=100)
    disk_usage: float = Field(ge=0, le=100)
    network_sent_mb: float = Field(ge=0)

@app.get("/")
def home():
    return {
        "message": "Welcome to AI-Powered AIOps",
        "status": "Running",
        "version": "2.0.0"
    }

@app.get("/health")
def health():
    return {
        "status": "healthy",
        "model_loaded": detector is not None
    }

@app.post("/predict")
def predict_anomaly(data: MetricsInput):

    metrics = np.array([[
        data.cpu_usage,
        data.memory_usage,
        data.disk_usage,
        data.network_sent_mb
    ]])

    try:
        result = detector.predict_details(metrics)

    except (ValueError, RuntimeError) as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    prediction = result["prediction"]

    if prediction == "Anomaly Detected":

        save_alert({
            "type": "AI Anomaly",
            "message": "Unusual system behaviour detected by AI model!",
            "value": max(
                data.cpu_usage,
                data.memory_usage,
                data.disk_usage
            ),
            "severity": "Critical",
            "source": "ml"
        })

    return {
        "prediction": prediction,
        "anomaly_score": result["anomaly_score"],
        "decision_score": result["decision_score"],
        "metrics": data.model_dump(),
        "timestamp": datetime.now(timezone.utc).isoformat()
    }
