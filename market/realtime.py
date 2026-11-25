from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from django.utils import dateformat, timezone

from .consumers import user_group


def notify_user(user_id, payload):
    """Push a JSON payload to every open browser tab of one user."""
    layer = get_channel_layer()
    if layer is None:
        return
    try:
        async_to_sync(layer.group_send)(user_group(user_id), {"type": "notify", "payload": payload})
    except Exception:  # never let a notification break saving a message
        pass


def message_payload(message):
    sender = message.sender
    return {
        "type": "message",
        "id": message.pk,
        "listing_id": message.listing_id,
        "listing_title": message.listing.title,
        "sender_id": sender.pk,
        "sender_name": sender.get_full_name() or sender.username,
        "body": message.body,
        "sent_at": message.sent_at.isoformat(),
        "sent_at_display": dateformat.format(timezone.localtime(message.sent_at), "M j, g:i a"),
        "url": f"/inbox/{message.listing_id}/{sender.pk}/",
    }
