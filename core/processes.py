"""Process monitoring module - list, sort, and filter running processes."""

import psutil


def get_process_list(sort_by="cpu", filter_text="", limit=50):
    """
    Get list of running processes with resource usage.

    Args:
        sort_by: Sort key - 'cpu', 'memory', 'pid', or 'name'
        filter_text: Filter processes by name (case-insensitive)
        limit: Maximum number of processes to return

    Returns:
        List of process dictionaries
    """
    processes = []

    for proc in psutil.process_iter(
        ["pid", "name", "cpu_percent", "memory_percent", "status", "username"]
    ):
        try:
            info = proc.info
            name = info.get("name", "")
            if not name:
                continue

            # Apply filter
            if filter_text and filter_text.lower() not in name.lower():
                continue

            processes.append({
                "pid": info.get("pid", 0),
                "name": name,
                "cpu_percent": round(info.get("cpu_percent", 0) or 0, 1),
                "memory_percent": round(info.get("memory_percent", 0) or 0, 1),
                "status": info.get("status", "unknown"),
                "username": info.get("username", "N/A") or "N/A",
            })
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            continue

    # Sort
    sort_keys = {
        "cpu": lambda p: p["cpu_percent"],
        "memory": lambda p: p["memory_percent"],
        "pid": lambda p: p["pid"],
        "name": lambda p: p["name"].lower(),
    }
    sort_fn = sort_keys.get(sort_by, sort_keys["cpu"])
    reverse = sort_by in ("cpu", "memory")
    processes.sort(key=sort_fn, reverse=reverse)

    return processes[:limit]


def get_process_count():
    """Get counts of processes by status."""
    total = 0
    running = 0
    sleeping = 0
    stopped = 0

    for proc in psutil.process_iter(["status"]):
        try:
            total += 1
            status = proc.info.get("status", "")
            if status == psutil.STATUS_RUNNING:
                running += 1
            elif status == psutil.STATUS_SLEEPING:
                sleeping += 1
            elif status == psutil.STATUS_STOPPED:
                stopped += 1
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    return {
        "total": total,
        "running": running,
        "sleeping": sleeping,
        "stopped": stopped,
    }
