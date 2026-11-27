
from fastapi import APIRouter, HTTPException, Query
from datetime import datetime

from backend.services.collector import collect_system_metrics
from backend.database.db import (
    save_alert,
    get_recent_alerts,
    acknowledge_alert,
    resolve_alert
)

router = APIRouter()

CPU_THRESHOLD = 80
MEMORY_THRESHOLD = 80
DISK_THRESHOLD = 85

@router.get("/alerts")
def get_alerts(
    severity: str = Query(None),
    status: str = Query(None),
    limit: int = Query(20, ge=1, le=500)
):

    metrics = collect_system_metrics()

    checks = [
        ("CPU", metrics["cpu_usage"], CPU_THRESHOLD, "Critical"),
        ("Memory", metrics["memory_usage"], MEMORY_THRESHOLD, "Critical"),
        ("Disk", metrics["disk_usage"], DISK_THRESHOLD, "Warning")
    ]

    for alert_type, value, threshold, level in checks:

        if value >= threshold:
            save_alert({
                "type": alert_type,
                "message": f"High {alert_type} usage detected!",
                "value": value,
                "severity": level,
                "source": "threshold"
            })

    alerts = get_recent_alerts(
        limit=limit,
        severity=severity,
        status=status
    )

    return {
        "timestamp": datetime.now().isoformat(),
        "total_alerts": len(alerts),
        "alerts": alerts
    }

@router.put("/alerts/{alert_id}/acknowledge")
def acknowledge(alert_id: int):

    success = acknowledge_alert(alert_id)

    if not success:
        raise HTTPException(
            status_code=404,
            detail="Alert not found or already acknowledged/resolved"
        )

    return {
        "message": "Alert acknowledged successfully",
        "alert_id": alert_id,
        "status": "Acknowledged"
    }

@router.put("/alerts/{alert_id}/resolve")
def resolve(alert_id: int):

    success = resolve_alert(alert_id)

    if not success:
        raise HTTPException(
            status_code=404,
            detail="Alert not found or already resolved"
        )

    return {
        "message": "Alert resolved successfully",
        "alert_id": alert_id,
        "status": "Resolved"
    }