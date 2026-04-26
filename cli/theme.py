"""Theme module - cyberpunk/hacker color palette and styles for rich."""

from rich.theme import Theme

# ═══════════════════════════════════════════════════════
#  CYBERPUNK HACKER THEME - Neon colors on dark canvas
# ═══════════════════════════════════════════════════════

COLORS = {
    "bg": "#0a0a0f",
    "panel_bg": "#12121a",
    "neon_green": "#00ff88",
    "neon_cyan": "#00e5ff",
    "neon_magenta": "#ff00ff",
    "neon_yellow": "#ffea00",
    "neon_red": "#ff3366",
    "neon_orange": "#ff7043",
    "neon_purple": "#b388ff",
    "dim_text": "#5a5a7a",
    "bright_white": "#e0e0ff",
    "muted_white": "#9e9ec0",
}

# Rich Theme definition
MONITOR_THEME = Theme({
    # General
    "title": "bold #00e5ff",
    "subtitle": "#9e9ec0",
    "label": "bold #e0e0ff",
    "value": "#00ff88",
    "dim": "#5a5a7a",
    "border": "#3a3a5a",

    # CPU
    "cpu.label": "bold #00e5ff",
    "cpu.value": "bold #00ff88",
    "cpu.bar_low": "#00ff88",
    "cpu.bar_mid": "#ffea00",
    "cpu.bar_high": "#ff3366",

    # Memory
    "mem.label": "bold #b388ff",
    "mem.value": "bold #00ff88",

    # Disk
    "disk.label": "bold #ff7043",
    "disk.value": "#e0e0ff",

    # Network
    "net.upload": "bold #ff00ff",
    "net.download": "bold #00e5ff",
    "net.label": "bold #ffea00",

    # Process table
    "proc.header": "bold #00e5ff",
    "proc.pid": "#b388ff",
    "proc.name": "#e0e0ff",
    "proc.cpu_high": "bold #ff3366",
    "proc.cpu_mid": "#ffea00",
    "proc.cpu_low": "#00ff88",

    # Alerts
    "alert.critical": "bold #ff3366 on #1a0010",
    "alert.warning": "bold #ffea00 on #1a1800",

    # System info
    "sys.label": "#9e9ec0",
    "sys.value": "#00e5ff",

    # Sparkline
    "spark.low": "#00ff88",
    "spark.mid": "#ffea00",
    "spark.high": "#ff3366",

    # Header / Footer
    "header": "bold #00e5ff on #0a0a1a",
    "footer": "#5a5a7a",
    "key": "bold #ff00ff",
})

# Box styling characters
BOX = {
    "h": "═",
    "v": "║",
    "tl": "╔",
    "tr": "╗",
    "bl": "╚",
    "br": "╝",
    "t": "╦",
    "b": "╩",
    "l": "╠",
    "r": "╣",
    "c": "╬",
}

# Sparkline characters (increasing intensity)
SPARK_CHARS = "▁▂▃▄▅▆▇█"

# Block characters for bar graphs
BLOCK_CHARS = "░▒▓█"


def get_usage_color(percent):
    """Get color based on usage percentage."""
    if percent < 50:
        return COLORS["neon_green"]
    elif percent < 80:
        return COLORS["neon_yellow"]
    else:
        return COLORS["neon_red"]


def get_usage_style(percent):
    """Get rich style name based on usage percentage."""
    if percent < 50:
        return "cpu.bar_low"
    elif percent < 80:
        return "cpu.bar_mid"
    else:
        return "cpu.bar_high"
