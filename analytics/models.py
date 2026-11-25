import uuid

from django.db import models


class Event(models.Model):
    """
    Outbox for events when Kafka isn't configured. The `consume_events` command
    processes them exactly like it would process messages from a Kafka topic.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    type = models.CharField(max_length=50)
    data = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)
    processed = models.BooleanField(default=False, db_index=True)

    class Meta:
        ordering = ["created_at"]

    def __str__(self):
        return f"{self.type} @ {self.created_at:%Y-%m-%d %H:%M}"


class EventCount(models.Model):
    """What the analytics consumer has counted so far, per event type."""

    type = models.CharField(max_length=50, primary_key=True)
    count = models.PositiveIntegerField(default=0)
    last_seen = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-count"]

    def __str__(self):
        return f"{self.type}: {self.count}"
