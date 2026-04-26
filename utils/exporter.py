"""Data exporter - export system snapshots to CSV and JSON."""

import csv
import json
import os
from datetime import datetime


def _get_export_dir():
    """Get or create the exports directory."""
    export_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "exports")
    os.makedirs(export_dir, exist_ok=True)
    return export_dir


def export_to_json(data, filename=None):
    """Export a data snapshot to JSON file."""
    export_dir = _get_export_dir()
    if filename is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"snapshot_{timestamp}.json"

    filepath = os.path.join(export_dir, filename)
    with open(filepath, "w") as f:
        json.dump(data, f, indent=2, default=str)

    return filepath


def export_to_csv(data, filename=None):
    """Export process list or metrics to CSV file."""
    export_dir = _get_export_dir()
    if filename is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"snapshot_{timestamp}.csv"

    filepath = os.path.join(export_dir, filename)

    if isinstance(data, list) and len(data) > 0:
        # Export list of dicts (e.g., process list)
        keys = data[0].keys()
        with open(filepath, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=keys)
            writer.writeheader()
            writer.writerows(data)
    elif isinstance(data, dict):
        # Export flat dict
        with open(filepath, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["metric", "value"])
            for key, value in data.items():
                writer.writerow([key, value])

    return filepath


def collect_snapshot(cpu_data, mem_data, swap_data, disk_data, net_data, proc_data):
    """Collect a full system snapshot for export."""
    return {
        "timestamp": datetime.now().isoformat(),
        "cpu": cpu_data,
        "memory": mem_data,
        "swap": swap_data,
        "disk": disk_data,
        "network": net_data,
        "processes": proc_data,
    }
