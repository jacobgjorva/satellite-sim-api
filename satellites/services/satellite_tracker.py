"""
Service for tracking satellite positions using TLE data and Skyfield
"""
import requests
from skyfield.api import load, EarthSatellite
from datetime import datetime
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync


def fetch_tle(norad_id):
    """Fetch TLE data from Celestrak for a given NORAD ID"""
    url = f"https://celestrak.org/NORAD/elements/gp.php?CATNR={norad_id}&FORMAT=TLE"
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    
    lines = response.text.strip().split('\n')
    if len(lines) >= 3:
        return lines[0].strip(), lines[1].strip(), lines[2].strip()
    raise ValueError(f"Invalid TLE data for NORAD ID {norad_id}")


def calculate_position(norad_id, name):
    """Calculate satellite position using TLE and Skyfield"""
    # Fetch TLE
    name_line, line1, line2 = fetch_tle(norad_id)
    
    # Create satellite object
    satellite = EarthSatellite(line1, line2, name, load.timescale())
    
    # Get current time
    ts = load.timescale()
    t = ts.now()
    
    # Calculate position
    geocentric = satellite.at(t)
    subpoint = geocentric.subpoint()
    
    return {
        "name": name,
        "norad": norad_id,
        "lat": round(subpoint.latitude.degrees, 4),
        "lon": round(subpoint.longitude.degrees, 4),
        "alt": round(subpoint.elevation.km, 2)
    }


def broadcast_satellite_position(position_data):
    """Send satellite position to all WebSocket clients"""
    channel_layer = get_channel_layer()
    async_to_sync(channel_layer.group_send)(
        "sat_live",
        {
            "type": "sat_update",
            "data": position_data
        }
    )

