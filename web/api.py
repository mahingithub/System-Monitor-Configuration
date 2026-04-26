"""Flask REST API - serves system monitoring data as JSON endpoints."""

from flask import Flask, Blueprint, jsonify, request, render_template
from flask_cors import CORS
import os

from core.cpu import get_cpu_usage, get_cpu_frequency, get_cpu_history, get_load_average
from core.memory import get_memory_usage, get_swap_usage
from core.disk import get_disk_usage, get_disk_io
from core.network import get_network_stats, get_network_history, get_network_interfaces
from core.processes import get_process_list, get_process_count
from core.system_info import get_system_info, get_current_time, get_current_datetime
from utils.alerts import check_alerts, get_active_alerts, get_alert_history
from core.sensors import get_battery_status, get_temperatures
from core.docker_mon import get_docker_stats


api = Blueprint("api", __name__)


@api.route("/api/cpu")
def api_cpu():
    """CPU usage data endpoint."""
    data = get_cpu_usage()
    data["frequency"] = get_cpu_frequency()
    data["history"] = get_cpu_history()
    data["load_average"] = get_load_average()
    return jsonify(data)


@api.route("/api/memory")
def api_memory():
    """Memory usage data endpoint."""
    return jsonify({
        "ram": get_memory_usage(),
        "swap": get_swap_usage(),
    })


@api.route("/api/disk")
def api_disk():
    """Disk usage data endpoint."""
    return jsonify({
        "partitions": get_disk_usage(),
        "io": get_disk_io(),
    })


@api.route("/api/processes")
def api_processes():
    """Process list endpoint with query parameters."""
    sort_by = request.args.get("sort", "cpu")
    filter_text = request.args.get("filter", "")
    limit = int(request.args.get("limit", 50))

    processes = get_process_list(sort_by=sort_by, filter_text=filter_text, limit=limit)
    counts = get_process_count()

    return jsonify({
        "processes": processes,
        "counts": counts,
    })


@api.route("/api/network")
def api_network():
    """Network stats endpoint."""
    return jsonify({
        "stats": get_network_stats(),
        "history": get_network_history(),
        "interfaces": get_network_interfaces(),
    })


@api.route("/api/system")
def api_system():
    """System information endpoint."""
    return jsonify(get_system_info())


@api.route("/api/alerts")
def api_alerts():
    """Alerts endpoint."""
    return jsonify({
        "active": get_active_alerts(),
        "history": get_alert_history(),
    })


@api.route("/api/all")
def api_all():
    """Combined data snapshot endpoint."""
    cpu_data = get_cpu_usage()
    mem_data = get_memory_usage()
    swap_data = get_swap_usage()
    disk_parts = get_disk_usage()

    # Check alerts
    check_alerts(
        cpu_data["overall"],
        mem_data["percent"],
        disk_parts,
        swap_data["percent"],
    )

    return jsonify({
        "timestamp": get_current_datetime(),
        "cpu": {
            **cpu_data,
            "frequency": get_cpu_frequency(),
            "history": get_cpu_history(),
            "load_average": get_load_average(),
        },
        "memory": {
            "ram": mem_data,
            "swap": swap_data,
        },
        "disk": {
            "partitions": disk_parts,
            "io": get_disk_io(),
        },
        "network": {
            "stats": get_network_stats(),
            "history": get_network_history(),
        },
        "processes": {
            "list": get_process_list(limit=30),
            "counts": get_process_count(),
        },
        "extras": {
            "battery": get_battery_status(),
            "temperature": get_temperatures(),
            "docker": get_docker_stats(),
        },
        "system": get_system_info(),
        "alerts": get_active_alerts(),
    })


def create_app():
    """Create and configure the Flask application."""
    template_dir = os.path.join(os.path.dirname(__file__), "templates")
    static_dir = os.path.join(os.path.dirname(__file__), "static")

    app = Flask(
        __name__,
        template_folder=template_dir,
        static_folder=static_dir,
    )
    CORS(app)

    app.register_blueprint(api)

    @app.route("/")
    def index():
        """Serve the web dashboard."""
        return render_template("index.html")

    return app
