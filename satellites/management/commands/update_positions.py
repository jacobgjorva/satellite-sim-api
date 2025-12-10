from django.core.management.base import BaseCommand

from satellites.models import Satellite, Position
from satellites.services.tracker import fetch_satellite, get_position

class Command(BaseCommand):
    def handle(self, *args, **options):
        for sat_obj in Satellite.objects.all():
            sat = fetch_satellite(sat_obj.norad_id)
            lat, lon, alt = get_position(sat)
            Position.objects.create(
                satellite=sat_obj,
                lat=lat, lon=lon, alt=alt
            )
            print(f"{sat_obj.name}: saved {lat:.4f}, {lon:.4f}, {alt:.2f} km")
