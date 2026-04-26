"""System information module - OS details, uptime, load averages."""

import psutil
import platform
import time
from datetime import datetime


def get_system_info():
    """Get general system information."""
    boot_time = psutil.boot_time()
    uptime_seconds = time.time() - boot_time

    return {
        "hostname": platform.node(),
        "os": platform.system(),
        "os_release": platform.release(),
        "os_version": platform.version(),
        "architecture": platform.machine(),
        "processor": platform.processor() or "N/A",
        "python_version": platform.python_version(),
        "boot_time": datetime.fromtimestamp(boot_time).strftime("%Y-%m-%d %H:%M:%S"),
        "uptime": get_uptime_formatted(uptime_seconds),
        "uptime_seconds": uptime_seconds,
    }


def get_uptime_formatted(seconds=None):
    """Convert uptime seconds to human-readable format."""
    if seconds is None:
        seconds = time.time() - psutil.boot_time()

    days = int(seconds // 86400)
    hours = int((seconds % 86400) // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)

    parts = []
    if days > 0:
        parts.append(f"{days}d")
    if hours > 0:
        parts.append(f"{hours}h")
    if minutes > 0:
        parts.append(f"{minutes}m")
    parts.append(f"{secs}s")

    return " ".join(parts)


def get_current_time():
    """Get current formatted time."""
    return datetime.now().strftime("%H:%M:%S")


def get_current_datetime():
    """Get current formatted date and time."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
