#!/usr/bin/env python3
"""
System Resource Monitor — CLI Entry Point
==========================================
Real-time terminal dashboard for monitoring CPU, memory, disk, network, and processes.

Usage:
    python main.py [options]

Options:
    --refresh-rate SECONDS   Set refresh interval (default: 1.0)
    --no-color              Disable colored output
    --export                Export a single snapshot and exit

Controls:
    Q       Quit
    C       Sort processes by CPU
    M       Sort processes by Memory
    P       Sort processes by PID
    N       Sort processes by Name
    E       Export snapshot to JSON
    ↑/↓     Scroll process list
"""

import sys
import os
import argparse

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def main():
    parser = argparse.ArgumentParser(
        description="System Resource Monitor — Real-time CLI Dashboard",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Controls:
  Q       Quit the dashboard
  C       Sort processes by CPU usage
  M       Sort processes by memory usage
  P       Sort processes by PID
  N       Sort processes by name
  E       Export current snapshot to JSON
  ↑/↓     Scroll through process list
        """,
    )
    parser.add_argument(
        "--refresh-rate",
        type=float,
        default=1.0,
        help="Refresh interval in seconds (default: 1.0)",
    )
    parser.add_argument(
        "--no-color",
        action="store_true",
        help="Disable colored output",
    )
    parser.add_argument(
        "--export",
        action="store_true",
        help="Export a single snapshot to JSON and exit",
    )

    args = parser.parse_args()

    # Handle single export mode
    if args.export:
        from core.cpu import get_cpu_usage, get_cpu_frequency, get_load_average
        from core.memory import get_memory_usage, get_swap_usage
        from core.disk import get_disk_usage, get_disk_io
        from core.network import get_network_stats
        from core.processes import get_process_list
        from core.system_info import get_system_info
        from utils.exporter import export_to_json, collect_snapshot

        import time
        # Pre-warm psutil
        get_cpu_usage()
        time.sleep(1)

        cpu = get_cpu_usage()
        mem = get_memory_usage()
        swap = get_swap_usage()
        disk = get_disk_usage()
        net = get_network_stats()
        procs = get_process_list(limit=30)

        snapshot = collect_snapshot(cpu, mem, swap, disk, net, procs)
        snapshot["system"] = get_system_info()

        filepath = export_to_json(snapshot)
        print(f"✓ Snapshot exported to: {filepath}")
        return

    # Disable color if requested
    if args.no_color:
        os.environ["NO_COLOR"] = "1"

    # Launch dashboard
    try:
        from cli.dashboard import Dashboard

        print("\033[2J\033[H", end="")  # Clear screen
        print("\033[1;36m◆ Starting System Monitor...\033[0m\n")

        dashboard = Dashboard(refresh_rate=args.refresh_rate)
        dashboard.run()

    except KeyboardInterrupt:
        print("\n\033[1;32m◆ System Monitor stopped.\033[0m")
    except ImportError as e:
        print(f"\033[1;31m✗ Missing dependency: {e}\033[0m")
        print("  Run: pip install -r requirements.txt")
        sys.exit(1)
    except Exception as e:
        print(f"\033[1;31m✗ Error: {e}\033[0m")
        sys.exit(1)


if __name__ == "__main__":
    main()
