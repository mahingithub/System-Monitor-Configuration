"""Memory monitoring module - RAM and swap usage tracking."""

import psutil


def _format_bytes(bytes_val):
    """Convert bytes to human-readable format."""
    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if bytes_val < 1024.0:
            return f"{bytes_val:.1f} {unit}"
        bytes_val /= 1024.0
    return f"{bytes_val:.1f} PB"


def get_memory_usage():
    """Get RAM usage statistics."""
    mem = psutil.virtual_memory()
    return {
        "total": mem.total,
        "used": mem.used,
        "available": mem.available,
        "percent": mem.percent,
        "total_fmt": _format_bytes(mem.total),
        "used_fmt": _format_bytes(mem.used),
        "available_fmt": _format_bytes(mem.available),
        "cached": getattr(mem, "cached", 0),
        "cached_fmt": _format_bytes(getattr(mem, "cached", 0)),
        "buffers": getattr(mem, "buffers", 0),
        "buffers_fmt": _format_bytes(getattr(mem, "buffers", 0)),
    }


def get_swap_usage():
    """Get swap memory usage statistics."""
    swap = psutil.swap_memory()
    return {
        "total": swap.total,
        "used": swap.used,
        "free": swap.free,
        "percent": swap.percent,
        "total_fmt": _format_bytes(swap.total),
        "used_fmt": _format_bytes(swap.used),
        "free_fmt": _format_bytes(swap.free),
    }
