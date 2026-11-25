"""Week 9-II: real-time (Channels), background tasks (Celery) and the event stream."""
from asgiref.sync import async_to_sync, sync_to_async
from channels.layers import get_channel_layer
from channels.routing import URLRouter
from channels.testing import WebsocketCommunicator
from django.contrib.auth.models import AnonymousUser
from django.core import mail
from django.test import override_settings
from django.urls import reverse
from PIL import Image

from analytics.models import Event, EventCount
from market.models import Listing, ListingPhoto, Message
from market.routing import websocket_urlpatterns
from market.tasks import email_listings_export, resize_listing_photos

from .helpers import CampusTestCase, image_file

TEST_LAYER = {"default": {"BACKEND": "channels.layers.InMemoryChannelLayer"}}


def ws_app(user):
    """The websocket router with a fixed logged-in user (instead of the session cookie)."""
    router = URLRouter(websocket_urlpatterns)

    async def app(scope, receive, send):
        scope["user"] = user
        return await router(scope, receive, send)

    return app


@override_settings(CHANNEL_LAYERS=TEST_LAYER)
class WebSocketTests(CampusTestCase):
    def test_guest_is_refused(self):
        async def run():
            comm = WebsocketCommunicator(ws_app(AnonymousUser()), "/ws/notifications/")
            connected, code = await comm.connect()
            return connected, code

        connected, code = async_to_sync(run)()
        self.assertFalse(connected)
        self.assertEqual(code, 4401)

    def test_ping_pong_and_group_notification(self):
        seller = self.seller

        async def run():
            comm = WebsocketCommunicator(ws_app(seller), "/ws/notifications/")
            connected, _ = await comm.connect()
            await comm.send_json_to({"type": "ping"})
            pong = await comm.receive_json_from()
            await get_channel_layer().group_send(f"user_{seller.pk}", {"type": "notify", "payload": {"type": "message", "body": "hi"}})
            pushed = await comm.receive_json_from()
            await comm.disconnect()
            return connected, pong, pushed

        connected, pong, pushed = async_to_sync(run)()
        self.assertTrue(connected)
        self.assertEqual(pong["type"], "pong")
        self.assertEqual(pushed["body"], "hi")

    def test_new_message_is_pushed_to_recipient(self):
        seller, buyer, listing = self.seller, self.buyer, self.listing

        def send_message():
            self.login(buyer)
            with self.captureOnCommitCallbacks(execute=True):
                self.client.post(reverse("market:conversation", args=[listing.pk, seller.pk]), {"body": "Is it still available?"})

        async def run():
            comm = WebsocketCommunicator(ws_app(seller), "/ws/notifications/")
            await comm.connect()
            await sync_to_async(send_message)()
            event = await comm.receive_json_from(timeout=2)
            await comm.send_json_to({"type": "read", "id": event["id"]})
            unread = await comm.receive_json_from(timeout=2)
            await comm.disconnect()
            return event, unread

        event, unread = async_to_sync(run)()
        self.assertEqual(unread, {"type": "unread", "unread_count": 0})
        self.assertTrue(Message.objects.get(pk=event["id"]).is_read)
        self.assertEqual(event["type"], "message")
        self.assertEqual(event["body"], "Is it still available?")
        self.assertEqual(event["sender_id"], buyer.pk)
        self.assertEqual(event["unread_count"], 1)


class AjaxChatTests(CampusTestCase):
    def test_ajax_send_returns_json(self):
        self.login(self.buyer)
        r = self.client.post(
            reverse("market:conversation", args=[self.listing.pk, self.seller.pk]),
            {"body": "Hello!"},
            HTTP_X_REQUESTED_WITH="XMLHttpRequest",
        )
        self.assertEqual(r.status_code, 200)
        self.assertTrue(r.json()["ok"])
        self.assertEqual(Message.objects.get().body, "Hello!")


class CeleryTaskTests(CampusTestCase):
    def test_new_message_queues_email(self):
        self.login(self.buyer)
        with self.captureOnCommitCallbacks(execute=True):
            self.client.post(reverse("market:conversation", args=[self.listing.pk, self.seller.pk]), {"body": "Can we meet Friday?"})
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("Starting Out with Python", mail.outbox[0].subject)
        self.assertEqual(mail.outbox[0].to, ["seller@college.ca"])

    def test_export_view_emails_csv(self):
        self.login(self.seller)
        r = self.client.post(reverse("market:export_listings"), follow=True)
        self.assertContains(r, "Export started")
        self.assertEqual(len(mail.outbox), 1)
        name, content, mime = mail.outbox[0].attachments[0]
        self.assertEqual(mime, "text/csv")
        self.assertIn("Starting Out with Python", content)

    def test_export_api_returns_202(self):
        self.login(self.seller)
        r = self.client.post("/api/v1/me/export/")
        self.assertEqual(r.status_code, 202)
        self.assertEqual(r.json()["status"], "queued")

    def test_export_requires_login(self):
        r = self.client.post(reverse("market:export_listings"))
        self.assertEqual(r.status_code, 302)
        self.assertEqual(len(mail.outbox), 0)

    def test_task_can_run_directly(self):
        self.assertEqual(email_listings_export(self.seller.pk), 1)

    def test_big_photo_is_resized(self):
        photo = ListingPhoto.objects.create(listing=self.listing, image=image_file(size=(3000, 2000)))
        self.assertEqual(resize_listing_photos.delay(self.listing.pk).get(), 1)
        photo.refresh_from_db()
        with photo.image.open("rb") as f:
            self.assertEqual(max(Image.open(f).size), 1600)

    def test_small_photo_left_alone(self):
        ListingPhoto.objects.create(listing=self.listing, image=image_file(size=(800, 600)))
        self.assertEqual(resize_listing_photos(self.listing.pk), 0)


@override_settings(KAFKA_BOOTSTRAP_SERVERS="")
class EventStreamTests(CampusTestCase):
    def test_listing_created_and_sold_events(self):
        self.login(self.seller)
        data = {"title": "Clean Code", "category": "BOOK", "condition": "GOOD", "price": "20", "course_code": "", "isbn": "", "description": ""}
        self.client.post(reverse("market:listing_create"), data)
        listing = Listing.objects.get(title="Clean Code")
        self.client.post(reverse("market:listing_toggle_sold", args=[listing.pk]))
        self.assertEqual(list(Event.objects.values_list("type", flat=True)), ["listing_created", "listing_sold"])

    def test_consumer_counts_outbox_events(self):
        from django.core.management import call_command

        from analytics.events import publish_event

        publish_event("listing_created", listing_id=1)
        publish_event("listing_created", listing_id=2)
        publish_event("message_sent", listing_id=1)
        call_command("consume_events", "--once", stdout=open("/dev/null", "w"))
        self.assertEqual(EventCount.objects.get(type="listing_created").count, 2)
        self.assertEqual(EventCount.objects.get(type="message_sent").count, 1)
        self.assertFalse(Event.objects.filter(processed=False).exists())
        # Running again doesn't double count.
        call_command("consume_events", "--once", stdout=open("/dev/null", "w"))
        self.assertEqual(EventCount.objects.get(type="listing_created").count, 2)

    def test_kafka_producer_used_when_configured(self):
        from unittest import mock

        from analytics import events

        fake = mock.Mock()
        with override_settings(KAFKA_BOOTSTRAP_SERVERS="kafka:9092"), mock.patch.object(events, "_kafka_producer", return_value=fake):
            events.publish_event("listing_sold", listing_id=5)
        topic, payload = fake.send.call_args.args
        self.assertEqual(topic, "campusswap-events")
        self.assertEqual(payload["type"], "listing_sold")
        self.assertFalse(Event.objects.exists())

    def test_kafka_down_falls_back_to_outbox(self):
        from unittest import mock

        from analytics import events

        with override_settings(KAFKA_BOOTSTRAP_SERVERS="kafka:9092"), mock.patch.object(events, "_kafka_producer", side_effect=OSError("no broker")):
            events.publish_event("listing_sold", listing_id=5)
        self.assertEqual(Event.objects.get().type, "listing_sold")

    def test_dashboard_shows_event_counts(self):
        from django.contrib.auth.models import Permission

        EventCount.objects.create(type="listing_created", count=7)
        self.seller.user_permissions.add(Permission.objects.get(codename="view_report"))
        self.login(self.seller)
        self.assertContains(self.client.get(reverse("market:dashboard")), "listing_created")
