"""
python manage.py consume_events          # keep running, process events as they arrive
python manage.py consume_events --once   # process what's waiting, then stop

Reads from the Kafka topic when KAFKA_BOOTSTRAP_SERVERS is set, otherwise from
the database outbox.
"""
import json
import time

from django.conf import settings
from django.core.management.base import BaseCommand

from analytics.events import apply_event
from analytics.models import Event


class Command(BaseCommand):
    help = "Analytics consumer: counts CampusSwap events from Kafka (or the local outbox)."

    def add_arguments(self, parser):
        parser.add_argument("--once", action="store_true", help="Process waiting events and exit.")

    def handle(self, *args, **opts):
        if settings.KAFKA_BOOTSTRAP_SERVERS:
            return self.from_kafka(opts["once"])
        while True:
            n = self.from_outbox()
            if n:
                self.stdout.write(f"Processed {n} event(s) from the outbox.")
            if opts["once"]:
                return
            time.sleep(2)

    def from_outbox(self):
        n = 0
        for event in Event.objects.filter(processed=False)[:500]:
            apply_event({"type": event.type, "data": event.data})
            Event.objects.filter(pk=event.pk).update(processed=True)
            n += 1
        return n

    def from_kafka(self, once):
        from kafka import KafkaConsumer

        consumer = KafkaConsumer(
            settings.KAFKA_EVENTS_TOPIC,
            bootstrap_servers=settings.KAFKA_BOOTSTRAP_SERVERS.split(","),
            group_id="campusswap-analytics",
            auto_offset_reset="earliest",
            value_deserializer=lambda b: json.loads(b.decode()),
            consumer_timeout_ms=5000 if once else float("inf"),
        )
        self.stdout.write(f"Listening on Kafka topic “{settings.KAFKA_EVENTS_TOPIC}”…")
        n = 0
        for record in consumer:
            apply_event(record.value)
            n += 1
            self.stdout.write(f"  {record.value['type']}")
        consumer.close()
        self.stdout.write(self.style.SUCCESS(f"Processed {n} event(s) from Kafka."))
