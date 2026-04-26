"""Sensor monitoring module - battery and temperature."""

import psutil
import datetime

def get_battery_status():
    """Get battery status and percentage."""
    try:
        battery = getattr(psutil, "sensors_battery", lambda: None)()
        if battery is None:
            return {"available": False}
        
        # Format time left
        time_left_str = "Calculating..."
        if battery.secsleft == psutil.POWER_TIME_UNLIMITED or battery.power_plugged:
            time_left_str = "Plugged In"
        elif battery.secsleft == psutil.POWER_TIME_UNKNOWN:
            time_left_str = "Unknown"
        else:
            time_left_str = str(datetime.timedelta(seconds=int(battery.secsleft)))

        return {
            "available": True,
            "percent": round(battery.percent, 1),
            "plugged_in": battery.power_plugged,
            "time_left": time_left_str
        }
    except Exception:
        return {"available": False}

def get_temperatures():
    """Get system temperatures."""
    try:
        if not hasattr(psutil, "sensors_temperatures"):
            return {"available": False}
            
        temps = psutil.sensors_temperatures()
        if not temps:
            return {"available": False}
            
        result = {}
        for name, entries in temps.items():
            result[name] = [
                {
                    "label": entry.label or "Core",
                    "current": entry.current,
                    "high": entry.high,
                    "critical": entry.critical
                }
                for entry in entries
            ]
        
        return {
            "available": True,
            "data": result
        }
    except Exception:
        return {"available": False}
