
import sqlite3
from pathlib import Path
from datetime import datetime, timedelta, timezone

# Database location
DB_PATH = Path(__file__).resolve().parent / "aiops.db"

def current_time():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")

def get_connection():
    conn = sqlite3.connect(DB_PATH, timeout=10)
    conn.row_factory = sqlite3.Row
    return conn

# ==================================================
# DATABASE INITIALIZATION AND SAFE MIGRATION
# ==================================================

def init_db():

    conn = get_connection()

    try:
        cursor = conn.cursor()

        # System metrics table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS system_metrics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT,
                cpu_usage REAL,
                memory_usage REAL,
                disk_usage REAL,
                network_sent_mb REAL,
                network_received_mb REAL
            )
        """)

        # Alerts table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT,
                type TEXT,
                message TEXT,
                value REAL,
                severity TEXT,
                source TEXT
            )
        """)

        # Add new columns without deleting existing records
        metric_columns = {
            "hostname": "TEXT",
            "platform": "TEXT",
            "cpu_cores": "INTEGER",
            "physical_cpu_cores": "INTEGER",
            "memory_total_gb": "REAL",
            "memory_available_gb": "REAL",
            "disk_total_gb": "REAL",
            "disk_read_mb": "REAL",
            "disk_write_mb": "REAL",
            "network_upload_speed_mbps": "REAL",
            "network_download_speed_mbps": "REAL"
        }

        alert_columns = {
            "status": "TEXT NOT NULL DEFAULT 'New'",
            "acknowledged_at": "TEXT",
            "resolved_at": "TEXT"
        }

        for table, columns in [
            ("system_metrics", metric_columns),
            ("alerts", alert_columns)
        ]:

            existing_columns = {
                row["name"]
                for row in cursor.execute(
                    f"PRAGMA table_info({table})"
                ).fetchall()
            }

            for column, definition in columns.items():

                if column not in existing_columns:
                    cursor.execute(
                        f"ALTER TABLE {table} "
                        f"ADD COLUMN {column} {definition}"
                    )

        # Database indexes
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_metrics_timestamp
            ON system_metrics(timestamp)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_alerts_timestamp
            ON alerts(timestamp)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_alerts_status
            ON alerts(status)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_alerts_severity
            ON alerts(severity)
        """)

        conn.commit()

    finally:
        conn.close()

# ==================================================
# SAVE SYSTEM METRICS
# ==================================================

def save_metrics(metrics):

    conn = get_connection()

    try:
        conn.execute("""
            INSERT INTO system_metrics (
                timestamp,
                cpu_usage,
                memory_usage,
                disk_usage,
                network_sent_mb,
                network_received_mb,
                hostname,
                platform,
                cpu_cores,
                physical_cpu_cores,
                memory_total_gb,
                memory_available_gb,
                disk_total_gb,
                disk_read_mb,
                disk_write_mb,
                network_upload_speed_mbps,
                network_download_speed_mbps
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            metrics.get("timestamp", current_time()),
            metrics.get("cpu_usage", 0),
            metrics.get("memory_usage", 0),
            metrics.get("disk_usage", 0),
            metrics.get("network_sent_mb", 0),
            metrics.get("network_received_mb", 0),
            metrics.get("hostname"),
            metrics.get("platform"),
            metrics.get("cpu_cores"),
            metrics.get("physical_cpu_cores"),
            metrics.get("memory_total_gb"),
            metrics.get("memory_available_gb"),
            metrics.get("disk_total_gb"),
            metrics.get("disk_read_mb"),
            metrics.get("disk_write_mb"),
            metrics.get("network_upload_speed_mbps"),
            metrics.get("network_download_speed_mbps")
        ))

        conn.commit()

    finally:
        conn.close()

# ==================================================
# SAVE ALERT WITH DUPLICATE PREVENTION
# ==================================================

def save_alert(alert):

    conn = get_connection()

    try:
        cursor = conn.cursor()

        alert_type = alert.get("type", "Unknown")
        source = alert.get("source", "system")

        cutoff = (
            datetime.now(timezone.utc) - timedelta(minutes=5)
        ).isoformat()

        cursor.execute("""
            SELECT id FROM alerts
            WHERE type = ?
            AND source = ?
            AND timestamp >= ?
            AND status != 'Resolved'
            ORDER BY id DESC
            LIMIT 1
        """, (alert_type, source, cutoff))

        if cursor.fetchone():
            return False

        cursor.execute("""
            INSERT INTO alerts (
                timestamp,
                type,
                message,
                value,
                severity,
                source,
                status
            )
            VALUES (?, ?, ?, ?, ?, ?, 'New')
        """, (
            current_time(),
            alert_type,
            alert.get("message", "Anomaly detected"),
            alert.get("value", 0),
            alert.get("severity", "Warning"),
            source
        ))

        conn.commit()
        return True

    finally:
        conn.close()

# ==================================================
# GET RECENT ALERTS
# ==================================================

def get_recent_alerts(limit=20, severity=None, status=None):

    conn = get_connection()

    try:
        query = "SELECT * FROM alerts WHERE 1=1"
        params = []

        if severity:
            query += " AND severity = ?"
            params.append(severity)

        if status:
            query += " AND status = ?"
            params.append(status)

        query += " ORDER BY id DESC LIMIT ?"
        params.append(max(1, min(int(limit), 500)))

        rows = conn.execute(query, params).fetchall()

        return [dict(row) for row in rows]

    finally:
        conn.close()

# ==================================================
# ACKNOWLEDGE ALERT
# ==================================================

def acknowledge_alert(alert_id):

    conn = get_connection()

    try:
        cursor = conn.execute("""
            UPDATE alerts
            SET status = 'Acknowledged',
                acknowledged_at = ?
            WHERE id = ?
            AND status = 'New'
        """, (current_time(), alert_id))

        conn.commit()
        return cursor.rowcount > 0

    finally:
        conn.close()

# ==================================================
# RESOLVE ALERT
# ==================================================

def resolve_alert(alert_id):

    conn = get_connection()

    try:
        cursor = conn.execute("""
            UPDATE alerts
            SET status = 'Resolved',
                resolved_at = ?
            WHERE id = ?
            AND status != 'Resolved'
        """, (current_time(), alert_id))

        conn.commit()
        return cursor.rowcount > 0

    finally:
        conn.close()

# ==================================================
# GET HISTORICAL SYSTEM METRICS
# ==================================================

def get_recent_metrics(limit=100):

    conn = get_connection()

    try:
        rows = conn.execute("""
            SELECT *
            FROM system_metrics
            ORDER BY id DESC
            LIMIT ?
        """, (max(1, min(int(limit), 5000)),)).fetchall()

        return [dict(row) for row in rows]

    finally:
        conn.close()

# Initialize database
init_db()