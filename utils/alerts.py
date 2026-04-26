"""Alert system - monitors thresholds and generates warnings."""

from datetime import datetime
from collections import deque


# Default thresholds
THRESHOLDS = {
    "cpu": 90.0,
    "memory": 85.0,
    "disk": 95.0,
    "swap": 80.0,
}

# Alert history (last 100 alerts)
_alert_history = deque(maxlen=100)
_active_alerts = {}


def check_alerts(cpu_pct, mem_pct, disk_partitions, swap_pct=0):
    """
    Check system metrics against thresholds and generate alerts.

    Returns list of active alert messages.
    """
    alerts = []
    now = datetime.now().strftime("%H:%M:%S")

    # CPU alert
    if cpu_pct > THRESHOLDS["cpu"]:
        alert = {
            "type": "cpu",
            "level": "critical",
            "message": f"⚠ CPU usage critical: {cpu_pct:.1f}%",
            "time": now,
            "value": cpu_pct,
        }
        alerts.append(alert)
        _active_alerts["cpu"] = alert
    else:
        _active_alerts.pop("cpu", None)

    # Memory alert
    if mem_pct > THRESHOLDS["memory"]:
        alert = {
            "type": "memory",
            "level": "critical",
            "message": f"⚠ Memory usage high: {mem_pct:.1f}%",
            "time": now,
            "value": mem_pct,
        }
        alerts.append(alert)
        _active_alerts["memory"] = alert
    else:
        _active_alerts.pop("memory", None)

    # Disk alerts
    if disk_partitions:
        for part in disk_partitions:
            pct = part.get("percent", 0)
            mp = part.get("mountpoint", "?")
            if pct > THRESHOLDS["disk"]:
                key = f"disk_{mp}"
                alert = {
                    "type": "disk",
                    "level": "warning",
                    "message": f"⚠ Disk {mp} nearly full: {pct:.1f}%",
                    "time": now,
                    "value": pct,
                }
                alerts.append(alert)
                _active_alerts[key] = alert
            else:
                _active_alerts.pop(f"disk_{mp}", None)

    # Swap alert
    if swap_pct > THRESHOLDS["swap"]:
        alert = {
            "type": "swap",
            "level": "warning",
            "message": f"⚠ Swap usage high: {swap_pct:.1f}%",
            "time": now,
            "value": swap_pct,
        }
        alerts.append(alert)
        _active_alerts["swap"] = alert
    else:
        _active_alerts.pop("swap", None)

    # Add new alerts to history
    for alert in alerts:
        _alert_history.append(alert)

    return alerts


def get_active_alerts():
    """Get currently active alerts."""
    return list(_active_alerts.values())


def get_alert_history():
    """Get alert history."""
    return list(_alert_history)


def set_threshold(metric, value):
    """Update a threshold value."""
    if metric in THRESHOLDS:
        THRESHOLDS[metric] = float(value)
