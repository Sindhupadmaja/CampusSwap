"""
Week 9-II – event stream.

The website *produces* events ("listing_created", "listing_sold", "message_sent").
A separate analytics process *consumes* them and keeps the counts. The two never
call each other directly – Kafka sits in between – so analytics can be slow, down
or replaced without affecting the website.
"""
import json
import logging
import uuid

from django.conf import settings
from django.utils import timezone

log = logging.getLogger(__name__)
_producer = None


def _kafka_producer():
    global _producer
    if _producer is None:
        from kafka import KafkaProducer

        _producer = KafkaProducer(
            bootstrap_servers=settings.KAFKA_BOOTSTRAP_SERVERS.split(","),
            value_serializer=lambda v: json.dumps(v).encode(),
            acks=1,
            linger_ms=10,
        )
    return _producer


def publish_event(event_type, **data):
    """Send one event. Never raises: analytics must not break the website."""
    event = {"id": str(uuid.uuid4()), "type": event_type, "data": data, "at": timezone.now().isoformat()}
    if settings.KAFKA_BOOTSTRAP_SERVERS:
        try:
            _kafka_producer().send(settings.KAFKA_EVENTS_TOPIC, event)
            return event
        except Exception as exc:  # Kafka down: keep the event in the outbox instead
            log.warning("Kafka unavailable (%s); storing event in the outbox", exc)
    from .models import Event

    try:
        Event.objects.create(id=event["id"], type=event_type, data=data)
    except Exception as exc:
        log.warning("Could not store event: %s", exc)
    return event


def apply_event(event):
    """What the consumer does with each event: count it."""
    from django.db.models import F

    from .models import EventCount

    obj, created = EventCount.objects.get_or_create(type=event["type"], defaults={"count": 1, "last_seen": timezone.now()})
    if not created:
        EventCount.objects.filter(pk=obj.pk).update(count=F("count") + 1, last_seen=timezone.now())
