import json
from channels.generic.websocket import AsyncWebsocketConsumer


class KitchenConsumer(AsyncWebsocketConsumer):
    """Broadcasts real-time order updates to a branch's Kitchen Display System."""

    async def connect(self):
        self.branch = self.scope["url_route"]["kwargs"]["branch"]
        self.group_name = f"kds_{self.branch}"
        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def order_event(self, event):
        await self.send(text_data=json.dumps(event["payload"]))
