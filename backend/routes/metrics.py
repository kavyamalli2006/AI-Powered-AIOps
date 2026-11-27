
from fastapi import APIRouter, Query

from backend.services.collector import collect_system_metrics

from backend.database.db import (
    init_db,
    save_metrics,
    get_recent_metrics
)

# Create API router
router = APIRouter()

# Initialize database
init_db()

# ==================================================
# GET CURRENT SYSTEM METRICS
# ==================================================

@router.get("/metrics")
def get_metrics():

    # Collect current system metrics
    metrics = collect_system_metrics()

    # Save metrics into SQLite database
    save_metrics(metrics)

    return metrics

# ==================================================
# GET HISTORICAL SYSTEM METRICS
# ==================================================

@router.get("/metrics/history")
def metrics_history(
    limit: int = Query(default=500, ge=1, le=5000)
):

    # Fetch historical records from database
    records = get_recent_metrics(limit=limit)

    return {
        "total_records": len(records),
        "metrics": records
    }