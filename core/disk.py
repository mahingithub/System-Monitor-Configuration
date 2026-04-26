"""Disk monitoring module - partition usage and I/O statistics."""

import psutil
import time

_last_disk_io = None
_last_disk_time = None


def _format_bytes(bytes_val):
    """Convert bytes to human-readable format."""
    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if bytes_val < 1024.0:
            return f"{bytes_val:.1f} {unit}"
        bytes_val /= 1024.0
    return f"{bytes_val:.1f} PB"


def get_disk_usage():
    """Get disk usage for all mounted partitions."""
    partitions = []
    for part in psutil.disk_partitions(all=False):
        try:
            usage = psutil.disk_usage(part.mountpoint)
            partitions.append({
                "device": part.device,
                "mountpoint": part.mountpoint,
                "fstype": part.fstype,
                "total": usage.total,
                "used": usage.used,
                "free": usage.free,
                "percent": usage.percent,
                "total_fmt": _format_bytes(usage.total),
                "used_fmt": _format_bytes(usage.used),
                "free_fmt": _format_bytes(usage.free),
            })
        except (PermissionError, OSError):
            continue
    return partitions


def get_disk_io():
    """Get disk I/O rates (read/write bytes per second)."""
    global _last_disk_io, _last_disk_time

    try:
        current_io = psutil.disk_io_counters()
        current_time = time.time()

        if _last_disk_io is None or _last_disk_time is None:
            _last_disk_io = current_io
            _last_disk_time = current_time
            return {
                "read_speed": 0,
                "write_speed": 0,
                "read_speed_fmt": "0 B/s",
                "write_speed_fmt": "0 B/s",
            }

        elapsed = current_time - _last_disk_time
        if elapsed <= 0:
            elapsed = 1

        read_speed = (current_io.read_bytes - _last_disk_io.read_bytes) / elapsed
        write_speed = (current_io.write_bytes - _last_disk_io.write_bytes) / elapsed

        _last_disk_io = current_io
        _last_disk_time = current_time

        return {
            "read_speed": read_speed,
            "write_speed": write_speed,
            "read_speed_fmt": _format_bytes(read_speed) + "/s",
            "write_speed_fmt": _format_bytes(write_speed) + "/s",
        }
    except Exception:
        return {
            "read_speed": 0,
            "write_speed": 0,
            "read_speed_fmt": "0 B/s",
            "write_speed_fmt": "0 B/s",
        }
