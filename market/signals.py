"""
When a message is saved, three things happen after the database commit:
  1. real-time: the recipient's open pages get it instantly (Channels)
  2. background: an email notification is queued (Celery)
  3. event stream: a "message_sent" event is published (Kafka)
"""
from django.db import transaction
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Message

# seed_demo switches this off so loading sample data doesn't email everyone.
ENABLED = True


@receiver(post_save, sender=Message)
def message_created(sender, instance, created, **kwargs):
    if not created or not ENABLED:
        return

    def after_commit():
        from analytics.events import publish_event

        from .realtime import message_payload, notify_user
        from .tasks import email_new_message

        payload = message_payload(instance)
        payload["unread_count"] = Message.objects.filter(recipient_id=instance.recipient_id, is_read=False).count()
        notify_user(instance.recipient_id, payload)
        email_new_message.delay(instance.pk)
        publish_event("message_sent", listing_id=instance.listing_id)

    transaction.on_commit(after_commit)
