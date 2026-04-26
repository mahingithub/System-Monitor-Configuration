#!/usr/bin/env python3
"""
System Resource Monitor — Web Server Entry Point
=================================================
Launches the Flask web dashboard at http://localhost:5050

Usage:
    python server.py [options]

Options:
    --port PORT     Set server port (default: 5050)
    --debug         Enable debug mode
    --host HOST     Set host address (default: 0.0.0.0)
"""

import sys
import os
import argparse

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def main():
    parser = argparse.ArgumentParser(
        description="System Resource Monitor — Web Dashboard Server",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=5050,
        help="Server port (default: 5050)",
    )
    parser.add_argument(
        "--host",
        default="0.0.0.0",
        help="Host address (default: 0.0.0.0)",
    )
    parser.add_argument(
        "--debug",
        action="store_true",
        help="Enable Flask debug mode",
    )

    args = parser.parse_args()

    try:
        from core.cpu import get_cpu_usage
        # Pre-warm psutil
        get_cpu_usage()

        from web.api import create_app

        app = create_app()

        print(f"\033[1;36m◆ System Monitor Web Dashboard\033[0m")
        print(f"\033[1;36m{'═' * 42}\033[0m")
        print(f"  Server:  \033[1;32mhttp://localhost:{args.port}\033[0m")
        print(f"  Host:    {args.host}")
        print(f"  Debug:   {'ON' if args.debug else 'OFF'}")
        print(f"\033[1;36m{'═' * 42}\033[0m")
        print(f"  \033[90mPress Ctrl+C to stop\033[0m\n")

        app.run(
            host=args.host,
            port=args.port,
            debug=args.debug,
            threaded=True,
        )

    except KeyboardInterrupt:
        print("\n\033[1;32m◆ Web server stopped.\033[0m")
    except ImportError as e:
        print(f"\033[1;31m✗ Missing dependency: {e}\033[0m")
        print("  Run: pip install -r requirements.txt")
        sys.exit(1)
    except Exception as e:
        print(f"\033[1;31m✗ Error: {e}\033[0m")
        sys.exit(1)


if __name__ == "__main__":
    main()
