"""Docker monitoring module - simple container stats without requiring heavy dependencies."""

import subprocess
import json

def get_docker_stats():
    """Get basic docker container counts and status."""
    try:
        # Check if docker is available and running
        version_proc = subprocess.run(
            ["docker", "info", "--format", "{{json .}}"], 
            capture_output=True, 
            text=True, 
            timeout=2
        )
        
        if version_proc.returncode != 0:
            return {"available": False, "status": "Not Running"}
            
        # Parse output if possible, else just return available
        try:
            info = json.loads(version_proc.stdout)
            return {
                "available": True,
                "status": "Running",
                "containers_total": info.get("Containers", 0),
                "containers_running": info.get("ContainersRunning", 0),
                "containers_stopped": info.get("ContainersStopped", 0),
                "containers_paused": info.get("ContainersPaused", 0),
            }
        except json.JSONDecodeError:
            # Docker is there but output wasn't json (older docker versions)
            pass

        # Manual fallback
        ps_proc = subprocess.run(["docker", "ps", "-q"], capture_output=True, text=True, timeout=2)
        running_count = len(ps_proc.stdout.strip().split('\n')) if ps_proc.stdout.strip() else 0
        
        return {
            "available": True,
            "status": "Running",
            "containers_total": "Unknown",
            "containers_running": running_count,
            "containers_stopped": "Unknown",
            "containers_paused": "Unknown",
        }
        
    except (subprocess.TimeoutExpired, FileNotFoundError):
        return {"available": False, "status": "Not Installed"}
    except Exception:
        return {"available": False, "status": "Error Error"}
