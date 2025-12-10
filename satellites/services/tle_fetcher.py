import requests
from skyfield.api import EarthSatellite, load


def fetch_tle(norad_id):
    url = f"https://celestrak.org/NORAD/elements/gp.php?CATNR={norad_id}&FORMAT=tle"
    r = requests.get(url, timeout=5)
    lines = r.text.strip().split("\n")
    return lines[1], lines[2]


def fetch_satellite(norad_id):
    """Fetch TLE and return EarthSatellite object"""
    url = f"https://celestrak.org/NORAD/elements/gp.php?CATNR={norad_id}&FORMAT=tle"
    lines = requests.get(url, timeout=5).text.strip().split("\n")
    ts = load.timescale()
    return EarthSatellite(lines[1], lines[2], lines[0], ts)

