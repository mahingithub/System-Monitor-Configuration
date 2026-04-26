# System Resource Monitor Dashboard

A professional, real-time CLI + Web dashboard for monitoring system resources — CPU, memory, disk, network, and processes. Built for an Operating System course project.

> **Viva Line:** "The system is primarily a CLI-based OS monitoring tool, while the localhost dashboard provides an additional visualization layer for better usability."

---

## Features

### CLI Dashboard
- Real-time CPU usage with per-core breakdown and sparkline history
- Memory (RAM + Swap) monitoring with usage bars
- Disk partition usage and I/O speeds
- Network upload/download speeds with sparkline graphs
- Process list with sorting (CPU/MEM/PID/Name) and scrolling
- Keyboard controls for interactive navigation
- Alert system (high CPU/memory/disk warnings)
- Data export to JSON
- Cyberpunk hacker-style theme with neon colors

### Web Dashboard
- Beautiful dark-themed web interface
- Live-updating Chart.js graphs (CPU, memory, network)
- Per-core CPU visualization
- Disk partition bars
- Process table with sort/filter controls
- Auto-refresh every 1 second
- REST API endpoints for all metrics

---

## Architecture

```
System Hardware
    ↓
Data Collection Layer (psutil)
    ↓
Processing Layer (formatters, aggregators, history)
    ↓
┌──────────────────┬────────────────────┐
│  CLI Dashboard   │   Web Dashboard    │
│  (rich library)  │  (Flask + Chart.js)│
└──────────────────┴────────────────────┘
```

### Folder Structure

```
project os/
├── core/                    # Data collection modules
│   ├── cpu.py               # CPU monitoring
│   ├── memory.py            # RAM & Swap
│   ├── disk.py              # Disk usage & I/O
│   ├── network.py           # Network speeds
│   ├── processes.py         # Process list
│   └── system_info.py       # System details & uptime
├── cli/                     # Terminal dashboard
│   ├── dashboard.py         # Main CLI layout engine
│   ├── widgets.py           # Custom progress bars & sparklines
│   └── theme.py             # Color palette & styles
├── web/                     # Web dashboard
│   ├── api.py               # Flask REST API
│   ├── templates/
│   │   └── index.html       # Dashboard page
│   └── static/
│       ├── css/style.css    # Dark theme styles
│       └── js/dashboard.js  # Live charts & updates
├── utils/                   # Utilities
│   ├── alerts.py            # Threshold alerts
│   ├── logger.py            # Rotating file logger
│   └── exporter.py          # CSV/JSON export
├── main.py                  # CLI entry point
├── server.py                # Web server entry point
├── run.sh                   # Launcher script
└── requirements.txt         # Dependencies
```

---

## Installation

### Prerequisites
- Python 3.7+
- pip

### Setup

```bash
# Install dependencies
pip install -r requirements.txt

# Or use the launcher
chmod +x run.sh
./run.sh install
```

---

## Usage

### CLI Dashboard

```bash
python main.py
```

Options:
```
--refresh-rate SECONDS   Set refresh interval (default: 1.0)
--no-color              Disable colored output
--export                Export a single snapshot and exit
```

### Web Dashboard

```bash
python server.py
```

Then open [http://localhost:5050](http://localhost:5050) in your browser.

Options:
```
--port PORT     Set server port (default: 5050)
--host HOST     Set host address (default: 0.0.0.0)
--debug         Enable Flask debug mode
```

### Both (CLI + Web)

```bash
./run.sh both
```

---

## CLI Keyboard Controls

| Key | Action |
|-----|--------|
| `Q` | Quit dashboard |
| `C` | Sort processes by CPU usage |
| `M` | Sort processes by memory usage |
| `P` | Sort processes by PID |
| `N` | Sort processes by name |
| `E` | Export snapshot to JSON |
| `↑/↓` | Scroll process list |

---

## Web API Endpoints

| Endpoint | Description |
|----------|-------------|
| `GET /api/cpu` | CPU usage, frequency, load average |
| `GET /api/memory` | RAM and swap usage |
| `GET /api/disk` | Disk partitions and I/O |
| `GET /api/network` | Network speeds and totals |
| `GET /api/processes` | Process list (sortable, filterable) |
| `GET /api/system` | System info, uptime |
| `GET /api/alerts` | Active and historical alerts |
| `GET /api/all` | Combined data snapshot |

---

## Technologies

| Component | Technology |
|-----------|-----------|
| Data Collection | `psutil` (cross-platform) |
| CLI Rendering | `rich` (Python TUI library) |
| Web Framework | `Flask` |
| Web Charts | `Chart.js` (CDN) |
| Fonts | JetBrains Mono, Inter |

---

## Compatibility

- **macOS** ✓
- **Linux (Ubuntu/Kali)** ✓
- **Windows** ✓ (via psutil)

---

## License

Educational project for Operating System course.
