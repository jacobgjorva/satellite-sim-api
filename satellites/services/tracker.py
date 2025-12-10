import requests

from skyfield.api import EarthSatellite, load

ts = load.timescale()

def fetch_satellite(norad_id):
    url = f"https://celestrak.org/NORAD/elements/gp.php?CATNR={norad_id}&FORMAT=tle"
    lines = requests.get(url).text.strip().split("\n")
    return EarthSatellite(lines[1], lines[2], lines[0], ts)

def get_position(sat):
    t = ts.now()
    pos = sat.at(t).subpoint()
    return pos.latitude.degrees, pos.longitude.degrees, pos.elevation.km


