"""
Week 9-II – real-time features with Django Channels.

Every logged-in browser opens one WebSocket to /ws/notifications/ and joins a
group named after the user ("user_7"). When someone sends them a message,
`market.realtime.notify_user()` pushes it into that group, and the page shows it
instantly: a new chat bubble, a toast and an updated unread badge.
"""
from channels.db import database_sync_to_async
from channels.generic.websocket import AsyncJsonWebsocketConsumer


def user_group(user_id):
    return f"user_{user_id}"


class NotificationConsumer(AsyncJsonWebsocketConsumer):
    async def connect(self):
        user = self.scope.get("user")
        if user is None or not user.is_authenticated:
            await self.close(code=4401)  # guests don't get a socket
            return
        self.group = user_group(user.id)
        await self.channel_layer.group_add(self.group, self.channel_name)
        await self.accept()

    async def disconnect(self, code):
        if hasattr(self, "group"):
            await self.channel_layer.group_discard(self.group, self.channel_name)

    async def receive_json(self, content, **kwargs):
        # "ping" keeps the connection alive; "read" says the user saw a message live.
        kind = content.get("type")
        if kind == "ping":
            await self.send_json({"type": "pong"})
        elif kind == "read":
            n = await self.mark_read(content.get("id"))
            await self.send_json({"type": "unread", "unread_count": n})

    @database_sync_to_async
    def mark_read(self, message_id):
        from .models import Message

        mine = Message.objects.filter(recipient=self.scope["user"], is_read=False)
        if isinstance(message_id, int):
            mine.filter(pk=message_id).update(is_read=True)  # only ever your own messages
        return mine.count()

    # Called by group_send(..., {"type": "notify", ...})
    async def notify(self, event):
        await self.send_json(event["payload"])
