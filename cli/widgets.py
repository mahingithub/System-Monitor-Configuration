"""Custom widgets - progress bars, sparklines, and styled tables for rich."""

from rich.text import Text
from rich.table import Table
from rich.panel import Panel
from rich.progress_bar import ProgressBar
from rich import box

from .theme import SPARK_CHARS, COLORS, get_usage_color, get_usage_style


def make_sparkline(values, width=30):
    """Create an ASCII sparkline graph from a list of values."""
    if not values:
        return Text("" * width, style="dim")

    max_val = max(values) if max(values) > 0 else 1
    min_val = min(values)
    val_range = max_val - min_val if max_val != min_val else 1

    # Pad or trim to width
    if len(values) < width:
        padded = [0] * (width - len(values)) + list(values)
    else:
        padded = list(values)[-width:]

    spark = Text()
    for v in padded:
        idx = int(((v - min_val) / val_range) * (len(SPARK_CHARS) - 1))
        idx = max(0, min(idx, len(SPARK_CHARS) - 1))
        char = SPARK_CHARS[idx]

        if v < max_val * 0.5:
            color = COLORS["neon_green"]
        elif v < max_val * 0.8:
            color = COLORS["neon_yellow"]
        else:
            color = COLORS["neon_red"]

        spark.append(char, style=color)

    return spark


def make_usage_bar(label, percent, used_fmt="", total_fmt="", width=25):
    """Create a colored usage bar with label and values."""
    text = Text()
    text.append(f" {label:<8}", style="label")

    # Build the bar
    filled = int((percent / 100) * width)
    empty = width - filled
    color = get_usage_color(percent)

    text.append(" [", style="dim")
    text.append("█" * filled, style=color)
    text.append("░" * empty, style="dim")
    text.append("] ", style="dim")

    text.append(f"{percent:5.1f}%", style=color)

    if used_fmt and total_fmt:
        text.append(f"  {used_fmt} / {total_fmt}", style="subtitle")

    return text


def make_usage_bar_simple(percent, width=20):
    """Create a simple colored bar without label."""
    filled = int((percent / 100) * width)
    empty = width - filled
    color = get_usage_color(percent)

    text = Text()
    text.append("█" * filled, style=color)
    text.append("░" * empty, style="dim")
    text.append(f" {percent:.0f}%", style=color)
    return text


def make_cpu_panel(cpu_data, cpu_freq, cpu_history, load_avg):
    """Create the CPU monitoring panel."""
    content = Text()

    # Overall CPU with sparkline
    overall = cpu_data["overall"]
    color = get_usage_color(overall)

    content.append(" CPU Usage  ", style="cpu.label")
    content.append(f"{overall:5.1f}%\n", style=color)
    content.append(" ")
    content.append_text(make_usage_bar_simple(overall, width=30))
    content.append("\n\n")

    # Sparkline history
    content.append(" History ", style="dim")
    content.append_text(make_sparkline(cpu_history, width=32))
    content.append("\n\n")

    # Per-core usage (compact)
    per_core = cpu_data["per_core"]
    cores_per_row = 2
    for i in range(0, len(per_core), cores_per_row):
        for j in range(cores_per_row):
            idx = i + j
            if idx < len(per_core):
                pct = per_core[idx]
                c = get_usage_color(pct)
                content.append(f" C{idx:<2}", style="dim")
                bar_w = 12
                filled = int((pct / 100) * bar_w)
                content.append("█" * filled, style=c)
                content.append("░" * (bar_w - filled), style="dim")
                content.append(f"{pct:5.1f}% ", style=c)
        content.append("\n")

    content.append("\n")

    # Frequency
    if cpu_freq["current"] > 0:
        content.append(f" Freq: ", style="dim")
        content.append(f"{cpu_freq['current']:.0f} MHz", style="value")
        if cpu_freq["max"] > 0:
            content.append(f" / {cpu_freq['max']:.0f} MHz\n", style="dim")
        else:
            content.append("\n")

    # Load average
    content.append(f" Load: ", style="dim")
    content.append(f"{load_avg['1min']}", style="value")
    content.append(" / ", style="dim")
    content.append(f"{load_avg['5min']}", style="value")
    content.append(" / ", style="dim")
    content.append(f"{load_avg['15min']}", style="value")
    content.append("  (1/5/15m)\n", style="dim")

    return Panel(
        content,
        title="[cpu.label]  CPU [/]",
        border_style="#3a3a5a",
        box=box.ROUNDED,
        padding=(0, 1),
    )


def make_memory_panel(mem_data, swap_data):
    """Create the memory monitoring panel."""
    content = Text()

    # RAM
    content.append(" RAM\n", style="mem.label")
    content.append_text(
        make_usage_bar(
            "Used",
            mem_data["percent"],
            mem_data["used_fmt"],
            mem_data["total_fmt"],
            width=22,
        )
    )
    content.append("\n")
    content.append(f"  Available: ", style="dim")
    content.append(f"{mem_data['available_fmt']}\n", style="value")

    if mem_data.get("cached", 0) > 0:
        content.append(f"  Cached:    ", style="dim")
        content.append(f"{mem_data['cached_fmt']}\n", style="value")

    content.append("\n")

    # Swap
    content.append(" SWAP\n", style="mem.label")
    if swap_data["total"] > 0:
        content.append_text(
            make_usage_bar(
                "Used",
                swap_data["percent"],
                swap_data["used_fmt"],
                swap_data["total_fmt"],
                width=22,
            )
        )
    else:
        content.append("  No swap configured", style="dim")
    content.append("\n")

    return Panel(
        content,
        title="[mem.label]  Memory [/]",
        border_style="#3a3a5a",
        box=box.ROUNDED,
        padding=(0, 1),
    )


def make_disk_panel(disk_partitions, disk_io):
    """Create the disk usage panel."""
    content = Text()

    for i, part in enumerate(disk_partitions[:4]):  # Show max 4 partitions
        mp = part["mountpoint"]
        if len(mp) > 15:
            mp = "..." + mp[-12:]
        content.append(f" {mp}\n", style="disk.label")
        content.append_text(
            make_usage_bar(
                "Used",
                part["percent"],
                part["used_fmt"],
                part["total_fmt"],
                width=18,
            )
        )
        content.append("\n")
        if i < len(disk_partitions) - 1:
            content.append("\n")

    # I/O rates
    content.append("\n I/O ", style="dim")
    content.append(f"R: {disk_io['read_speed_fmt']}", style="value")
    content.append(" | ", style="dim")
    content.append(f"W: {disk_io['write_speed_fmt']}\n", style="net.upload")

    return Panel(
        content,
        title="[disk.label]  Disk [/]",
        border_style="#3a3a5a",
        box=box.ROUNDED,
        padding=(0, 1),
    )


def make_network_panel(net_data, net_history):
    """Create the network monitoring panel."""
    content = Text()

    content.append(" ↑ Upload    ", style="net.upload")
    content.append(f"{net_data['upload_speed_fmt']}\n", style="value")

    content.append(" ↓ Download  ", style="net.download")
    content.append(f"{net_data['download_speed_fmt']}\n", style="value")

    content.append("\n")

    # Upload sparkline
    content.append(" ↑ ", style="net.upload")
    content.append_text(make_sparkline(net_history.get("upload", []), width=30))
    content.append("\n")

    # Download sparkline
    content.append(" ↓ ", style="net.download")
    content.append_text(make_sparkline(net_history.get("download", []), width=30))
    content.append("\n\n")

    # Totals
    content.append(f"  Total Sent: ", style="dim")
    content.append(f"{net_data['bytes_sent_fmt']}\n", style="value")
    content.append(f"  Total Recv: ", style="dim")
    content.append(f"{net_data['bytes_recv_fmt']}\n", style="value")

    content.append(f"  Packets:    ", style="dim")
    content.append(
        f"↑{net_data['packets_sent']}  ↓{net_data['packets_recv']}\n",
        style="subtitle",
    )

    return Panel(
        content,
        title="[net.label]  Network [/]",
        border_style="#3a3a5a",
        box=box.ROUNDED,
        padding=(0, 1),
    )


def make_process_table(processes, sort_by="cpu", scroll_offset=0, visible_rows=15):
    """Create the process list table."""
    table = Table(
        box=box.SIMPLE_HEAD,
        show_edge=False,
        pad_edge=False,
        expand=True,
        header_style="proc.header",
        row_styles=["", "on #0f0f18"],
    )

    # Sort indicator
    sort_arrows = {"cpu": " ↓", "memory": " ↓", "pid": " ↑", "name": " ↑"}

    table.add_column(
        "PID" + (sort_arrows.get("pid", "") if sort_by == "pid" else ""),
        style="proc.pid",
        width=8,
        justify="right",
    )
    table.add_column(
        "Name" + (sort_arrows.get("name", "") if sort_by == "name" else ""),
        style="proc.name",
        min_width=20,
        max_width=25,
        no_wrap=True,
    )
    table.add_column(
        "CPU%" + (" ↓" if sort_by == "cpu" else ""),
        width=8,
        justify="right",
    )
    table.add_column(
        "MEM%" + (" ↓" if sort_by == "memory" else ""),
        width=8,
        justify="right",
    )
    table.add_column("Status", width=10)
    table.add_column("User", width=12, no_wrap=True)

    # Apply scroll offset
    visible = processes[scroll_offset : scroll_offset + visible_rows]

    for proc in visible:
        # Color CPU based on usage
        cpu_pct = proc["cpu_percent"]
        if cpu_pct > 50:
            cpu_style = "proc.cpu_high"
        elif cpu_pct > 10:
            cpu_style = "proc.cpu_mid"
        else:
            cpu_style = "proc.cpu_low"

        # Color memory
        mem_pct = proc["memory_percent"]
        if mem_pct > 50:
            mem_style = "proc.cpu_high"
        elif mem_pct > 10:
            mem_style = "proc.cpu_mid"
        else:
            mem_style = "proc.cpu_low"

        # Status color
        status = proc["status"]
        if status == "running":
            status_str = f"[#00ff88]{status}[/]"
        elif status == "sleeping":
            status_str = f"[dim]{status}[/]"
        else:
            status_str = f"[#ffea00]{status}[/]"

        table.add_row(
            str(proc["pid"]),
            proc["name"][:25],
            f"[{cpu_style}]{cpu_pct:5.1f}[/]",
            f"[{mem_style}]{mem_pct:5.1f}[/]",
            status_str,
            proc["username"][:12],
        )

    return table


def make_alert_bar(alerts):
    """Create an alert notification bar."""
    if not alerts:
        return Text(" ✓ All systems nominal", style="#00ff88")

    text = Text()
    for i, alert in enumerate(alerts[:3]):  # Show max 3 alerts
        level = alert.get("level", "warning")
        style = "alert.critical" if level == "critical" else "alert.warning"
        text.append(f" {alert['message']} ", style=style)
        if i < min(len(alerts), 3) - 1:
            text.append(" │ ", style="dim")

    return text
