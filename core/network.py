"""Network monitoring module - upload/download speed tracking."""

import psutil
import time
from collections import deque

_last_net_io = None
_last_net_time = None
_upload_history = deque(maxlen=60)
_download_history = deque(maxlen=60)


def _format_bytes(bytes_val):
    """Convert bytes to human-readable format."""
    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if bytes_val < 1024.0:
            return f"{bytes_val:.1f} {unit}"
        bytes_val /= 1024.0
    return f"{bytes_val:.1f} PB"


def get_network_stats():
    """Get network upload/download speeds."""
    global _last_net_io, _last_net_time

    try:
        current_io = psutil.net_io_counters()
        current_time = time.time()

        if _last_net_io is None or _last_net_time is None:
            _last_net_io = current_io
            _last_net_time = current_time
            _upload_history.append(0)
            _download_history.append(0)
            return {
                "upload_speed": 0,
                "download_speed": 0,
                "upload_speed_fmt": "0 B/s",
                "download_speed_fmt": "0 B/s",
                "bytes_sent": current_io.bytes_sent,
                "bytes_recv": current_io.bytes_recv,
                "bytes_sent_fmt": _format_bytes(current_io.bytes_sent),
                "bytes_recv_fmt": _format_bytes(current_io.bytes_recv),
                "packets_sent": current_io.packets_sent,
                "packets_recv": current_io.packets_recv,
            }

        elapsed = current_time - _last_net_time
        if elapsed <= 0:
            elapsed = 1

        upload_speed = (current_io.bytes_sent - _last_net_io.bytes_sent) / elapsed
        download_speed = (current_io.bytes_recv - _last_net_io.bytes_recv) / elapsed

        _last_net_io = current_io
        _last_net_time = current_time

        _upload_history.append(upload_speed)
        _download_history.append(download_speed)

        return {
            "upload_speed": upload_speed,
            "download_speed": download_speed,
            "upload_speed_fmt": _format_bytes(upload_speed) + "/s",
            "download_speed_fmt": _format_bytes(download_speed) + "/s",
            "bytes_sent": current_io.bytes_sent,
            "bytes_recv": current_io.bytes_recv,
            "bytes_sent_fmt": _format_bytes(current_io.bytes_sent),
            "bytes_recv_fmt": _format_bytes(current_io.bytes_recv),
            "packets_sent": current_io.packets_sent,
            "packets_recv": current_io.packets_recv,
        }
    except Exception:
        return {
            "upload_speed": 0,
            "download_speed": 0,
            "upload_speed_fmt": "0 B/s",
            "download_speed_fmt": "0 B/s",
            "bytes_sent": 0,
            "bytes_recv": 0,
            "bytes_sent_fmt": "0 B",
            "bytes_recv_fmt": "0 B",
            "packets_sent": 0,
            "packets_recv": 0,
        }


def get_network_history():
    """Get rolling network speed history."""
    return {
        "upload": list(_upload_history),
        "download": list(_download_history),
    }


def get_network_interfaces():
    """Get list of network interfaces and their addresses."""
    interfaces = []
    addrs = psutil.net_if_addrs()
    stats = psutil.net_if_stats()

    for iface, addr_list in addrs.items():
        iface_info = {
            "name": iface,
            "is_up": stats[iface].isup if iface in stats else False,
            "speed": stats[iface].speed if iface in stats else 0,
            "addresses": [],
        }
        for addr in addr_list:
            if addr.family.name == "AF_INET":
                iface_info["addresses"].append({
                    "type": "IPv4",
                    "address": addr.address,
                })
        interfaces.append(iface_info)
    return interfaces
