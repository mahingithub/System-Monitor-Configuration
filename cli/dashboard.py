"""Main CLI Dashboard - renders the real-time terminal UI using rich."""

import sys
import time
import threading
from rich.console import Console
from rich.layout import Layout
from rich.panel import Panel
from rich.text import Text
from rich.live import Live
from rich import box

from .theme import MONITOR_THEME, COLORS
from .widgets import (
    make_cpu_panel,
    make_memory_panel,
    make_disk_panel,
    make_network_panel,
    make_process_table,
    make_alert_bar,
)

from core.cpu import get_cpu_usage, get_cpu_frequency, get_cpu_history, get_load_average
from core.memory import get_memory_usage, get_swap_usage
from core.disk import get_disk_usage, get_disk_io
from core.network import get_network_stats, get_network_history
from core.processes import get_process_list, get_process_count
from core.system_info import get_system_info, get_current_time
from core.sensors import get_battery_status, get_temperatures
from core.docker_mon import get_docker_stats

from utils.alerts import check_alerts, get_active_alerts
from utils.logger import setup_logger, log_metrics, log_alert
from utils.exporter import export_to_json, export_to_csv, collect_snapshot


class Dashboard:
    """Real-time system monitoring CLI dashboard."""

    def __init__(self, refresh_rate=1.0):
        self.console = Console(theme=MONITOR_THEME)
        self.refresh_rate = refresh_rate
        self.running = False

        # State
        self.sort_by = "cpu"
        self.filter_text = ""
        self.scroll_offset = 0
        self.show_help = False
        self.last_export_msg = ""
        self.export_msg_time = 0

        # Initialize logger
        setup_logger()

        # Pre-warm psutil (first call returns 0)
        get_cpu_usage()

    def _make_header(self, sys_info):
        """Create the header bar."""
        
        bat = get_battery_status()
        temp = get_temperatures()
        docker = get_docker_stats()
        
        header = Text()
        header.append("  ◆ SYSTEM MONITOR ", style="bold #00e5ff")
        header.append("│ ", style="#3a3a5a")
        header.append(f"{sys_info['hostname']}", style="bold #ff00ff")
        header.append(" │ ", style="#3a3a5a")
        header.append(f"{sys_info['os']} {sys_info['os_release']}", style="#9e9ec0")
        header.append(" │ ", style="#3a3a5a")
        
        if bat.get("available"):
            plug = "⚡" if bat.get("plugged_in") else "🔋"
            c = "bold #ff3366" if bat.get("percent", 100) < 20 and not bat.get("plugged_in") else "#00ff88"
            header.append(f"{plug} {bat['percent']}% ", style=c)
            header.append("│ ", style="#3a3a5a")
            
        if temp.get("available") and temp.get("data"):
            max_t = max([s["current"] for v in temp.get("data").values() for s in v] or [0])
            if max_t > 0:
                header.append(f"🌡️ {max_t:.1f}°C ", style="#ffea00" if max_t > 65 else "#00e5ff")
                header.append("│ ", style="#3a3a5a")
                
        if docker.get("available"):
            d_status = f"{docker['containers_running']} running" if docker['status'] == "Running" else docker['status']
            header.append(f"🐳 Docker: {d_status} ", style="bold #00e5ff" if docker['status'] == "Running" else "#9e9ec0")
            header.append("│ ", style="#3a3a5a")
            
        header.append(f"Uptime: {sys_info['uptime']}", style="#9e9ec0")
        header.append(" │ ", style="#3a3a5a")
        header.append(f"⏰ {get_current_time()}", style="bold #ffea00")
        return Panel(
            header,
            box=box.HEAVY,
            border_style="#1a1a3a",
            style="on #0a0a12",
            padding=(0, 0),
        )

    def _make_footer(self, proc_counts):
        """Create the footer with keyboard shortcuts."""
        footer = Text()
        footer.append("  ")

        shortcuts = [
            ("Q", "Quit"),
            ("C", "Sort CPU"),
            ("M", "Sort MEM"),
            ("P", "Sort PID"),
            ("N", "Sort Name"),
            ("F", "Filter"),
            ("E", "Export"),
            ("↑↓", "Scroll"),
        ]

        for key, desc in shortcuts:
            footer.append(f" {key} ", style="bold #ff00ff on #1a0030")
            footer.append(f" {desc} ", style="#9e9ec0")
            footer.append(" ", style="dim")

        footer.append("│ ", style="#3a3a5a")
        footer.append(
            f"Tasks: {proc_counts['total']} "
            f"(R:{proc_counts['running']} "
            f"S:{proc_counts['sleeping']})",
            style="#5a5a7a",
        )

        # Show export message if recent
        if self.last_export_msg and (time.time() - self.export_msg_time) < 3:
            footer.append(" │ ", style="#3a3a5a")
            footer.append(self.last_export_msg, style="bold #00ff88")

        return Panel(
            footer,
            box=box.SIMPLE,
            border_style="#1a1a3a",
            style="on #0a0a12",
            padding=(0, 0),
        )

    def _build_layout(self):
        """Build the full dashboard layout."""
        # Collect all data
        cpu_data = get_cpu_usage()
        cpu_freq = get_cpu_frequency()
        cpu_history = get_cpu_history()
        load_avg = get_load_average()

        mem_data = get_memory_usage()
        swap_data = get_swap_usage()

        disk_parts = get_disk_usage()
        disk_io = get_disk_io()

        net_data = get_network_stats()
        net_history = get_network_history()

        processes = get_process_list(
            sort_by=self.sort_by,
            filter_text=self.filter_text,
            limit=100,
        )
        proc_counts = get_process_count()

        sys_info = get_system_info()

        # Check alerts
        alerts = check_alerts(
            cpu_data["overall"],
            mem_data["percent"],
            disk_parts,
            swap_data["percent"],
        )

        # Log metrics periodically
        log_metrics(
            cpu_data["overall"],
            mem_data["percent"],
            swap_data["percent"],
            disk_io,
            net_data,
        )

        # Log any alerts
        for alert in alerts:
            log_alert(alert["message"])

        # Store data for export
        self._last_data = {
            "cpu": cpu_data,
            "cpu_freq": cpu_freq,
            "memory": mem_data,
            "swap": swap_data,
            "disk": disk_parts,
            "disk_io": disk_io,
            "network": net_data,
            "processes": processes[:20],
            "system": sys_info,
        }

        # Build layout
        layout = Layout()

        layout.split_column(
            Layout(name="header", size=3),
            Layout(name="alerts", size=3),
            Layout(name="body"),
            Layout(name="processes"),
            Layout(name="footer", size=3),
        )

        # Header
        layout["header"].update(self._make_header(sys_info))

        # Alert bar
        active_alerts = get_active_alerts()
        alert_content = make_alert_bar(active_alerts)
        layout["alerts"].update(
            Panel(
                alert_content,
                box=box.SIMPLE,
                border_style="#1a1a2a",
                padding=(0, 1),
            )
        )

        # Body: 2-column layout
        layout["body"].split_row(
            Layout(name="left", ratio=1),
            Layout(name="right", ratio=1),
        )

        # Left: CPU + Memory
        layout["left"].split_column(
            Layout(name="cpu", ratio=3),
            Layout(name="memory", ratio=2),
        )
        layout["left"]["cpu"].update(
            make_cpu_panel(cpu_data, cpu_freq, cpu_history, load_avg)
        )
        layout["left"]["memory"].update(make_memory_panel(mem_data, swap_data))

        # Right: Disk + Network
        layout["right"].split_column(
            Layout(name="disk", ratio=2),
            Layout(name="network", ratio=3),
        )
        layout["right"]["disk"].update(make_disk_panel(disk_parts, disk_io))
        layout["right"]["network"].update(
            make_network_panel(net_data, net_history)
        )

        # Process table
        filter_label = ""
        if self.filter_text:
            filter_label = f" │ Filter: '{self.filter_text}'"

        proc_table = make_process_table(
            processes,
            sort_by=self.sort_by,
            scroll_offset=self.scroll_offset,
            visible_rows=15,
        )
        layout["processes"].update(
            Panel(
                proc_table,
                title=f"[proc.header]  Processes [/][dim] │ Sort: {self.sort_by.upper()}{filter_label}[/]",
                border_style="#3a3a5a",
                box=box.ROUNDED,
                padding=(0, 1),
            )
        )

        # Footer
        layout["footer"].update(self._make_footer(proc_counts))

        return layout

    def _handle_input(self):
        """Handle keyboard input in a background thread."""
        import tty
        import termios
        import select

        fd = sys.stdin.fileno()
        old_settings = termios.tcgetattr(fd)

        try:
            tty.setcbreak(fd)
            while self.running:
                if select.select([sys.stdin], [], [], 0.1)[0]:
                    ch = sys.stdin.read(1)

                    if ch.lower() == "q":
                        self.running = False
                    elif ch.lower() == "c":
                        self.sort_by = "cpu"
                        self.scroll_offset = 0
                    elif ch.lower() == "m":
                        self.sort_by = "memory"
                        self.scroll_offset = 0
                    elif ch.lower() == "p":
                        self.sort_by = "pid"
                        self.scroll_offset = 0
                    elif ch.lower() == "n":
                        self.sort_by = "name"
                        self.scroll_offset = 0
                    elif ch.lower() == "f":
                        # Toggle filter (clear if set)
                        if self.filter_text:
                            self.filter_text = ""
                        else:
                            self.filter_text = ""  # Would need full input handling
                    elif ch.lower() == "e":
                        self._export_snapshot()
                    elif ch == "\x1b":
                        # Arrow key sequence
                        if select.select([sys.stdin], [], [], 0.05)[0]:
                            ch2 = sys.stdin.read(1)
                            if ch2 == "[":
                                if select.select([sys.stdin], [], [], 0.05)[0]:
                                    ch3 = sys.stdin.read(1)
                                    if ch3 == "A":  # Up
                                        self.scroll_offset = max(
                                            0, self.scroll_offset - 1
                                        )
                                    elif ch3 == "B":  # Down
                                        self.scroll_offset += 1
        except Exception:
            pass
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)

    def _export_snapshot(self):
        """Export current data snapshot."""
        try:
            if hasattr(self, "_last_data"):
                filepath = export_to_json(self._last_data)
                self.last_export_msg = f"✓ Exported to {filepath}"
                self.export_msg_time = time.time()
        except Exception as e:
            self.last_export_msg = f"✗ Export failed: {e}"
            self.export_msg_time = time.time()

    def run(self):
        """Start the dashboard."""
        self.running = True

        # Start input handler thread
        input_thread = threading.Thread(target=self._handle_input, daemon=True)
        input_thread.start()

        try:
            with Live(
                self._build_layout(),
                console=self.console,
                refresh_per_second=1,
                screen=True,
            ) as live:
                while self.running:
                    time.sleep(self.refresh_rate)
                    if self.running:
                        live.update(self._build_layout())
        except KeyboardInterrupt:
            self.running = False
        finally:
            self.running = False
            self.console.clear()
            self.console.print(
                "\n [bold #00ff88]◆ System Monitor stopped.[/]\n"
            )
