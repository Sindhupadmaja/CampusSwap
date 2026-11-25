"""
Week 9-II – background tasks (Celery).

These jobs are slow or can fail (image processing, sending email), so the web
request only *queues* them with .delay() and answers the user straight away.
A Celery worker picks them up from RabbitMQ and does the work.
"""
import csv
import io

from celery import shared_task
from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.mail import EmailMessage, send_mail
from PIL import Image, ImageOps

MAX_SIDE = 1600


@shared_task
def resize_listing_photos(listing_id):
    """Shrink big uploads to 1600 px, fix phone rotation and drop EXIF (location) data."""
    from .models import ListingPhoto

    done = 0
    for photo in ListingPhoto.objects.filter(listing_id=listing_id):
        try:
            with photo.image.open("rb") as f:
                img = Image.open(f)
                img.load()
            original_size = img.size
            img = ImageOps.exif_transpose(img).convert("RGB")
            img.thumbnail((MAX_SIDE, MAX_SIDE))
            if img.size == original_size and not photo.image.name.lower().endswith((".png", ".webp")):
                continue
            buf = io.BytesIO()
            img.save(buf, "JPEG", quality=85, optimize=True)
            with photo.image.open("wb") as f:
                f.write(buf.getvalue())
            done += 1
        except Exception:
            continue
    return done


@shared_task
def email_new_message(message_id):
    """Email the recipient that they have a new message (prints to the console in development)."""
    from .models import Message

    m = Message.objects.select_related("listing", "sender", "recipient").filter(pk=message_id).first()
    if m is None or not m.recipient.email:
        return False
    send_mail(
        subject=f"New message about “{m.listing.title}”",
        message=f"{m.sender.get_full_name() or m.sender.username} wrote:\n\n{m.body}\n\nReply on CampusSwap: /inbox/{m.listing_id}/{m.sender_id}/",
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[m.recipient.email],
    )
    return True


@shared_task
def email_listings_export(user_id):
    """Build a CSV of a student's listings and email it to them."""
    from .models import Listing

    user = get_user_model().objects.filter(pk=user_id).first()
    if user is None or not user.email:
        return 0
    rows = Listing.objects.filter(seller=user).select_related("course").order_by("-created_at")
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["id", "title", "price", "condition", "status", "course", "isbn", "views", "created"])
    for l in rows:
        writer.writerow([l.pk, l.title, l.price, l.get_condition_display(), l.get_status_display(),
                         l.course.code if l.course else "", l.isbn, l.view_count, l.created_at.date()])
    email = EmailMessage("Your CampusSwap listings", "Your listings are attached as a CSV file.", settings.DEFAULT_FROM_EMAIL, [user.email])
    email.attach("campusswap-listings.csv", buf.getvalue(), "text/csv")
    email.send()
    return rows.count()
