from skyfield.api import load


def propagate(satellite):
    """Calculate satellite position using skyfield.
    
    Args:
        satellite: EarthSatellite object from skyfield
        
    Returns:
        tuple: (lat, lon, alt) in degrees and km, or None if error
    """
    ts = load.timescale()
    t = ts.now()
    pos = satellite.at(t).subpoint()
    return pos.latitude.degrees, pos.longitude.degrees, pos.elevation.km
