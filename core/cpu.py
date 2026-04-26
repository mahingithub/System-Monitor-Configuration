"""CPU monitoring module - collects real-time CPU usage data."""

import psutil
from collections import deque

# Rolling history for sparkline graphs (last 60 readings)
_cpu_history = deque(maxlen=60)
_per_core_history = {}


def get_cpu_usage():
    """Get overall CPU usage percentage and per-core usage."""
    overall = psutil.cpu_percent(interval=0)
    per_core = psutil.cpu_percent(interval=0, percpu=True)

    # Update history
    _cpu_history.append(overall)

    for i, core_pct in enumerate(per_core):
        if i not in _per_core_history:
            _per_core_history[i] = deque(maxlen=60)
        _per_core_history[i].append(core_pct)

    return {
        "overall": overall,
        "per_core": per_core,
        "core_count": psutil.cpu_count(logical=True),
        "physical_cores": psutil.cpu_count(logical=False),
    }


def get_cpu_frequency():
    """Get CPU frequency information."""
    freq = psutil.cpu_freq()
    if freq:
        return {
            "current": round(freq.current, 0),
            "min": round(freq.min, 0),
            "max": round(freq.max, 0),
        }
    return {"current": 0, "min": 0, "max": 0}


def get_cpu_history():
    """Get rolling CPU usage history for sparkline graphs."""
    return list(_cpu_history)


def get_per_core_history():
    """Get per-core CPU usage history."""
    return {k: list(v) for k, v in _per_core_history.items()}


def get_load_average():
    """Get system load averages (1, 5, 15 minutes)."""
    try:
        load = psutil.getloadavg()
        return {
            "1min": round(load[0], 2),
            "5min": round(load[1], 2),
            "15min": round(load[2], 2),
        }
    except (AttributeError, OSError):
        return {"1min": 0, "5min": 0, "15min": 0}
