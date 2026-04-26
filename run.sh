#!/bin/bash
# ════════════════════════════════════════════════
# System Resource Monitor — Launcher Script
# ════════════════════════════════════════════════
# Usage:
#   ./run.sh cli    — Start CLI dashboard
#   ./run.sh web    — Start web dashboard
#   ./run.sh both   — Start both (web in background)
#   ./run.sh install — Install dependencies
# ════════════════════════════════════════════════

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

GREEN='\033[1;32m'
CYAN='\033[1;36m'
RED='\033[1;31m'
YELLOW='\033[1;33m'
NC='\033[0m'

print_banner() {
    echo -e "${CYAN}"
    echo "╔══════════════════════════════════════════╗"
    echo "║     ◆ SYSTEM RESOURCE MONITOR ◆         ║"
    echo "║     Real-time Dashboard v1.0             ║"
    echo "╚══════════════════════════════════════════╝"
    echo -e "${NC}"
}

install_deps() {
    echo -e "${YELLOW}Installing dependencies...${NC}"
    pip3 install -r requirements.txt
    echo -e "${GREEN}✓ Dependencies installed${NC}"
}

check_deps() {
    python3 -c "import psutil, rich, flask" 2>/dev/null || {
        echo -e "${RED}✗ Missing dependencies. Installing...${NC}"
        install_deps
    }
}

start_cli() {
    echo -e "${CYAN}Starting CLI Dashboard...${NC}"
    python3 main.py "$@"
}

start_web() {
    echo -e "${CYAN}Starting Web Dashboard...${NC}"
    echo -e "${GREEN}Open http://localhost:5050 in your browser${NC}"
    python3 server.py "$@"
}

start_both() {
    echo -e "${CYAN}Starting Web Server in background...${NC}"
    python3 server.py &
    WEB_PID=$!
    echo -e "${GREEN}Web server PID: $WEB_PID${NC}"
    echo -e "${GREEN}Web dashboard: http://localhost:5050${NC}"
    echo ""

    # Start CLI in foreground
    start_cli

    # Cleanup web server on exit
    echo -e "\n${YELLOW}Stopping web server...${NC}"
    kill $WEB_PID 2>/dev/null
    echo -e "${GREEN}✓ All stopped${NC}"
}

# Main
print_banner
check_deps

case "${1:-cli}" in
    cli)
        shift 2>/dev/null || true
        start_cli "$@"
        ;;
    web)
        shift 2>/dev/null || true
        start_web "$@"
        ;;
    both)
        shift 2>/dev/null || true
        start_both "$@"
        ;;
    install)
        install_deps
        ;;
    *)
        echo "Usage: $0 {cli|web|both|install}"
        echo ""
        echo "  cli     Start CLI terminal dashboard"
        echo "  web     Start web dashboard (localhost:5050)"
        echo "  both    Start both (web in background)"
        echo "  install Install Python dependencies"
        exit 1
        ;;
esac
