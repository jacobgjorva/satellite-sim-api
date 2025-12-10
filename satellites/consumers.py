import json
from channels.generic.websocket import AsyncWebsocketConsumer
from satellites.models import Satellite, Position

class LiveSatelliteConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        await self.channel_layer.group_add("sat_live", self.channel_name)
        await self.accept()
        await self.send(text_data=json.dumps({
            "type": "connection",
            "message": "Connected to live satellite feed",
            "status": "connected"
        }))

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard("sat_live", self.channel_name)

    async def sat_update(self, event):
        await self.send(text_data=json.dumps(event["data"]))
