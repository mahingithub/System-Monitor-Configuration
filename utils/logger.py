"""Logging system - records system metrics to rotating log files."""

import logging
import os
from datetime import datetime
from logging.handlers import RotatingFileHandler


_logger = None
_log_dir = None


def setup_logger(log_dir="logs"):
    """Initialize the rotating file logger."""
    global _logger, _log_dir

    # Create log directory relative to project root
    _log_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), log_dir)
    os.makedirs(_log_dir, exist_ok=True)

    _logger = logging.getLogger("sysmonitor")
    _logger.setLevel(logging.INFO)

    # Rotating file handler (max 5MB per file, keep 5 backups)
    log_file = os.path.join(_log_dir, "monitor.log")
    handler = RotatingFileHandler(
        log_file, maxBytes=5 * 1024 * 1024, backupCount=5
    )
    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    handler.setFormatter(formatter)

    if not _logger.handlers:
        _logger.addHandler(handler)

    return _logger


def log_metrics(cpu, memory, swap, disk_io, network):
    """Log a snapshot of system metrics."""
    if _logger is None:
        setup_logger()

    _logger.info(
        f"CPU: {cpu:.1f}% | "
        f"MEM: {memory:.1f}% | "
        f"SWAP: {swap:.1f}% | "
        f"DISK_R: {disk_io.get('read_speed_fmt', 'N/A')} | "
        f"DISK_W: {disk_io.get('write_speed_fmt', 'N/A')} | "
        f"NET_UP: {network.get('upload_speed_fmt', 'N/A')} | "
        f"NET_DN: {network.get('download_speed_fmt', 'N/A')}"
    )


def log_alert(alert_msg):
    """Log an alert event."""
    if _logger is None:
        setup_logger()
    _logger.warning(f"ALERT: {alert_msg}")


def log_event(event):
    """Log a general event."""
    if _logger is None:
        setup_logger()
    _logger.info(event)
