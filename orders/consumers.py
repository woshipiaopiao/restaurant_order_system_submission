import json
from channels.generic.websocket import AsyncWebsocketConsumer

class OrdersConsumer(AsyncWebsocketConsumer):
    group_name = "orders_stream"

    async def connect(self):
        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def receive(self, text_data=None, bytes_data=None):
        # Not expecting client messages; ignore or echo if needed
        pass

    async def orders_updated(self, event):
        await self.send(text_data=json.dumps({"type": "orders_updated"}))
