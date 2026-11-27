import psutil
import platform
import time
import threading

from datetime import datetime

# Store previous network counters for speed calculation
_previous_network = None
_previous_time = None
_network_lock = threading.Lock()

def collect_system_metrics():
    """Collect real-time system performance metrics."""

    global _previous_network, _previous_time

    # CPU information
    cpu_usage = psutil.cpu_percent(interval=0.2)
    cpu_cores = psutil.cpu_count(logical=True)
    physical_cores = psutil.cpu_count(logical=False)

    # Memory information
    memory = psutil.virtual_memory()

    # Disk information
    disk = psutil.disk_usage("/")
    disk_io = psutil.disk_io_counters()

    # Network information
    network = psutil.net_io_counters()
    current_time = time.monotonic()

    upload_speed = 0.0
    download_speed = 0.0

    with _network_lock:

        if _previous_network is not None:
            elapsed = current_time - _previous_time

            if elapsed > 0:
                upload_speed = (
                    network.bytes_sent - _previous_network.bytes_sent
                ) / (1024 ** 2) / elapsed

                download_speed = (
                    network.bytes_recv - _previous_network.bytes_recv
                ) / (1024 ** 2) / elapsed

        _previous_network = network
        _previous_time = current_time

    # Disk I/O information
    disk_read_mb = (
        round(disk_io.read_bytes / (1024 ** 2), 2)
        if disk_io else 0
    )

    disk_write_mb = (
        round(disk_io.write_bytes / (1024 ** 2), 2)
        if disk_io else 0
    )

    metrics = {
        "timestamp": datetime.now().isoformat(),
        "hostname": platform.node(),
        "platform": platform.system(),

        "cpu_usage": cpu_usage,
        "cpu_cores": cpu_cores,
        "physical_cpu_cores": physical_cores,

        "memory_usage": memory.percent,
        "memory_total_gb": round(memory.total / (1024 ** 3), 2),
        "memory_available_gb": round(memory.available / (1024 ** 3), 2),

        "disk_usage": disk.percent,
        "disk_total_gb": round(disk.total / (1024 ** 3), 2),
        "disk_read_mb": disk_read_mb,
        "disk_write_mb": disk_write_mb,

        # Cumulative network values (preserved for existing ML model)
        "network_sent_mb": round(
            network.bytes_sent / (1024 ** 2), 2
        ),
        "network_received_mb": round(
            network.bytes_recv / (1024 ** 2), 2
        ),

        # Network throughput
        "network_upload_speed_mbps": round(upload_speed, 3),
        "network_download_speed_mbps": round(download_speed, 3)
    }

    return metrics

if __name__ == "__main__":

    print("AI-Powered AIOps - Advanced System Monitoring")
    print("=" * 55)

    data = collect_system_metrics()

    for key, value in data.items():
        print(f"{key}: {value}")