"""
Management command to track THOR satellites and send positions via WebSocket
"""
import time
from django.core.management.base import BaseCommand
from satellites.services.satellite_tracker import calculate_position, broadcast_satellite_position


SATELLITES = [
    {"name": "THOR 5", "norad": 32487},
    {"name": "THOR 6", "norad": 36033},
    {"name": "THOR 7", "norad": 40613},
]


class Command(BaseCommand):
    help = 'Track THOR satellites and send positions via WebSocket'

    def add_arguments(self, parser):
        parser.add_argument(
            '--interval',
            type=int,
            default=60,
            help='Update interval in seconds (default: 60)'
        )

    def handle(self, *args, **options):
        interval = options['interval']
        
        self.stdout.write(f'Tracking satellites: {", ".join([s["name"] for s in SATELLITES])}')
        self.stdout.write(f'Update interval: {interval} seconds')
        
        try:
            while True:
                for satellite in SATELLITES:
                    try:
                        position = calculate_position(satellite["norad"], satellite["name"])
                        broadcast_satellite_position(position)
                        self.stdout.write(
                            f'{position["name"]}: lat={position["lat"]}, lon={position["lon"]}, alt={position["alt"]}km'
                        )
                    except Exception as e:
                        self.stdout.write(
                            self.style.ERROR(f'Error tracking {satellite["name"]}: {e}')
                        )
                
                time.sleep(interval)
                
        except KeyboardInterrupt:
            self.stdout.write(self.style.WARNING('\nStopped tracking'))

