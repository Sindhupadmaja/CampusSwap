"""
python manage.py seed_demo            # load demo data (skips if already loaded)
python manage.py seed_demo --reset    # wipe demo data and rebuild it
python manage.py seed_demo --offline  # never touch the network (cached or generated images only)

Real books (verified on Open Library) with their real covers, freely licensed
product photos from Wikimedia Commons, 12 student accounts with their own
passwords, plus conversations, reviews, favourites and reports.
Images come from market/seed_images/ (see `fetch_seed_images`); anything
missing is downloaded on the fly, and if that fails a cover is generated.
"""
import io
import random
from datetime import timedelta
from decimal import Decimal
from pathlib import Path

from django.contrib.auth import get_user_model
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone
from PIL import Image, ImageDraw, ImageFont

from market import seed_catalog as cat
from market.models import Course, Favourite, Listing, ListingPhoto, Message, Report, Review
from market.roles import ensure_moderators_group
from news.models import Article

from . import fetch_seed_images as _fetch
from .fetch_seed_images import CACHE, download, save_jpeg  # noqa: F401  (patched in tests)

User = get_user_model()

PALETTE = [(45, 85, 160), (225, 120, 40), (30, 120, 110), (170, 30, 50), (110, 40, 120), (20, 60, 120), (12, 75, 51), (90, 90, 110)]


def _font(size, bold=True):
    names = ["DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf", "Arial Bold.ttf" if bold else "Arial.ttf"]
    for n in names:
        try:
            return ImageFont.truetype(n, size)
        except OSError:
            continue
    return ImageFont.load_default()


def _wrap(draw, text, font, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        test = f"{cur} {w}".strip()
        if draw.textlength(test, font=font) <= width:
            cur = test
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def make_cover(title, subtitle, color, category, variant=0):
    """Draw a simple, attractive product image so the demo never shows broken photos."""
    W, H = 800, 600
    bg = (246, 245, 241) if variant == 0 else (232, 236, 243)
    img = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(img)
    r, g, b = color
    if category == "BOOK":
        # A book standing on a surface, slightly offset shadow.
        bx, by, bw, bh = 250, 70, 300, 440
        d.rounded_rectangle((bx + 14, by + 14, bx + bw + 14, by + bh + 14), 10, fill=(210, 208, 200))
        d.rounded_rectangle((bx, by, bx + bw, by + bh), 10, fill=color)
        d.rectangle((bx, by, bx + 22, by + bh), fill=(max(r - 40, 0), max(g - 40, 0), max(b - 40, 0)))
        d.rectangle((bx + 40, by + 40, bx + bw - 30, by + 46), fill=(255, 255, 255))
        font = _font(30)
        lines = _wrap(d, title, font, bw - 80)[:5]
        y = by + 70
        text_col = (255, 255, 255) if (r * 0.299 + g * 0.587 + b * 0.114) < 170 else (20, 20, 30)
        for line in lines:
            d.text((bx + 40, y), line, font=font, fill=text_col)
            y += 40
        if subtitle:
            d.text((bx + 40, by + bh - 60), subtitle, font=_font(22, bold=False), fill=text_col)
        if variant:
            d.text((40, H - 50), "Back cover / spine", font=_font(20, bold=False), fill=(120, 120, 130))
    else:
        d.rounded_rectangle((180, 110, 620, 490), 40, fill=color)
        d.rounded_rectangle((210, 140, 590, 460), 30, outline=(255, 255, 255), width=4)
        font = _font(34)
        lines = _wrap(d, title, font, 340)[:4]
        y = 300 - len(lines) * 22
        text_col = (255, 255, 255) if (r * 0.299 + g * 0.587 + b * 0.114) < 170 else (20, 20, 30)
        for line in lines:
            tw = d.textlength(line, font=font)
            d.text(((W - tw) / 2, y), line, font=font, fill=text_col)
            y += 44
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=85)
    return ContentFile(buf.getvalue())


class Command(BaseCommand):
    help = "Load realistic demo data for CampusSwap."

    def add_arguments(self, parser):
        parser.add_argument("--reset", action="store_true", help="Delete existing demo data first.")
        parser.add_argument("--offline", action="store_true", help="Don't download missing images.")

    # ------------------------------------------------------------ images
    def image_for(self, key, fallback):
        """Cached real image -> download it now -> generated cover."""
        path = CACHE / f"{key}.jpg"
        if not path.exists() and not self.offline:
            try:
                url = next(u for k, u in self.sources if k == key)
                save_jpeg(download(url, timeout=12), path)
                self.downloaded += 1
            except Exception:  # noqa: BLE001
                self.offline = True  # no network: stop trying for the rest of the run
        if path.exists():
            self.real += 1
            return ContentFile(path.read_bytes())
        self.generated += 1
        return fallback()

    def handle(self, *args, **opts):
        from market import signals

        signals.ENABLED = False  # no live pushes / emails / events for sample data
        try:
            return self._handle(*args, **opts)
        finally:
            signals.ENABLED = True

    @transaction.atomic
    def _handle(self, *args, **opts):
        from .fetch_seed_images import all_sources

        random.seed(7)
        self.offline = opts["offline"]
        self.sources = list(all_sources())
        self.real = self.generated = self.downloaded = 0
        demo_usernames = [s[0] for s in cat.STUDENTS] + [cat.ADMIN[0], cat.MODERATOR[0]]

        if opts["reset"]:
            for l in Listing.objects.all():
                for p in l.photos.all():
                    p.image.delete(save=False)
            Listing.objects.all().delete()
            Article.objects.all().delete()
            Course.objects.all().delete()
            User.objects.filter(username__in=demo_usernames).delete()
            self.stdout.write("Cleared old demo data.")

        if User.objects.filter(username="priya_s").exists():
            self.stdout.write(self.style.WARNING("Demo data already present – use --reset to rebuild."))
            return

        now = timezone.now()

        # ---- courses
        courses = {}
        for code, name, prog in cat.COURSES:
            courses[code], _ = Course.objects.get_or_create(code=code, defaults={"name": name, "program": prog})

        # ---- people
        users = {}
        for username, first, last, email, prog, password, bio in cat.STUDENTS:
            u = User.objects.create_user(username=username, email=email, password=password, first_name=first, last_name=last)
            User.objects.filter(pk=u.pk).update(date_joined=now - timedelta(days=random.randint(30, 400)))
            u.profile.program, u.profile.bio = prog, bio
            u.profile.save()
            users[username] = u

        a_user, a_email, a_pass = cat.ADMIN
        if not User.objects.filter(username=a_user).exists():
            User.objects.create_superuser(a_user, a_email, a_pass, first_name="CampusSwap", last_name="Team")
        m_user, m_first, m_last, m_email, m_pass = cat.MODERATOR
        mod = User.objects.create_user(m_user, m_email, m_pass, first_name=m_first, last_name=m_last, is_staff=True)
        # Week 5 – roles: moderators get their permissions through the "Moderators" group.
        mod.groups.add(ensure_moderators_group())

        # ---- listings: real books
        listings = {}
        hours = 3
        for i, (key, code, title, authors, isbn, _cover, ol, seller, price, cond, desc) in enumerate(cat.BOOKS):
            l = Listing.objects.create(
                seller=users[seller], course=courses[code], title=title, category=Listing.Category.TEXTBOOKS,
                condition=cond, price=Decimal(price), isbn=isbn,
                description=f"{desc}\n\nAuthor(s): {authors}\nISBN: {isbn}",
                view_count=random.randint(4, 90),
            )
            Listing.objects.filter(pk=l.pk).update(created_at=now - timedelta(hours=hours))
            hours += random.randint(4, 14)
            photo = ListingPhoto(listing=l, position=0)
            color = PALETTE[i % len(PALETTE)]
            photo.image.save(f"{key}.jpg", self.image_for(key, lambda t=title, c=code, col=color: make_cover(t, c, col, "BOOK")), save=True)
            listings[key] = l

        # ---- listings: other campus items
        for i, (key, _file, category, code, title, seller, price, cond, desc, *_credit) in enumerate(cat.ITEMS):
            l = Listing.objects.create(
                seller=users[seller], course=courses.get(code) if code else None, title=title, category=category,
                condition=cond, price=Decimal(price), description=desc, view_count=random.randint(2, 60),
            )
            Listing.objects.filter(pk=l.pk).update(created_at=now - timedelta(hours=hours))
            hours += random.randint(3, 12)
            photo = ListingPhoto(listing=l, position=0)
            color = PALETTE[(i + 3) % len(PALETTE)]
            photo.image.save(f"{key}.jpg", self.image_for(key, lambda t=title, col=color, c=category: make_cover(t, "", col, c)), save=True)
            listings[key] = l

        # ---- some items have already sold
        for key in ["gaddis", "mankiw", "kettle", "twoscoops"]:
            Listing.objects.filter(pk=listings[key].pk).update(status=Listing.Status.SOLD)

        # ---- conversations (buyer, listing key, [(who, text)], last message unread?)
        def convo(buyer, key, lines, unread=False, days_ago=2):
            l = listings[key]
            b = users[buyer]
            t = now - timedelta(days=days_ago)
            for j, (who, body) in enumerate(lines):
                sender, recipient = (b, l.seller) if who == "b" else (l.seller, b)
                is_last = j == len(lines) - 1
                m = Message.objects.create(listing=l, sender=sender, recipient=recipient, body=body, is_read=not (unread and is_last))
                Message.objects.filter(pk=m.pk).update(sent_at=t + timedelta(minutes=23 * j))

        convo("marcus_t", "pcc", [("b", "Hi Priya! Is Python Crash Course still available?"), ("s", "Yes! I'm at the library most afternoons."), ("b", "Would you take $25?"), ("s", "Deal. Tomorrow 2 pm at the library entrance?")], days_ago=4)
        convo("priya_s", "tortora", [("b", "Hey Aisha, is this the 16th edition for BIOL 1101?"), ("s", "Yes, exactly that one – barely used!")], unread=True, days_ago=1)
        convo("emily_c", "dbconcepts", [("b", "Is Database System Concepts still for sale? I need it for COMP 2052."), ("s", "It is! $70, or $65 if you can meet today."), ("b", "Today works – 4 pm at the cafeteria?")], unread=True, days_ago=0)
        convo("aisha_k", "ti84", [("b", "Does the calculator come with the cover?"), ("s", "Yep, slide cover and new batteries."), ("b", "Bought it – thanks Liam!")], days_ago=9)
        convo("sofia_r", "weygandt", [("b", "Is it really free of highlighting?"), ("s", "100% – only sticky notes, which I'll remove.")], days_ago=6)
        convo("zara_h", "doet", [("b", "Could you hold this until Friday?"), ("s", "Sure, I'll hold it for you.")], days_ago=3)
        convo("noah_b", "gaddis", [("b", "I'll take the Gaddis book!"), ("s", "Great, see you at 1 pm."), ("b", "Got it, thanks!")], days_ago=12)
        convo("daniel_n", "lamp", [("b", "Does the lamp still hold a charge?"), ("s", "Yes, about 6 hours on medium.")], days_ago=5)
        convo("olivia_w", "kotler", [("b", "Can you do $45 for the marketing book?"), ("s", "Meet me halfway at $48?"), ("b", "Works for me.")], days_ago=7)
        convo("emily_c", "learnsql", [("b", "Hi Mei! Is Learning SQL still available?"), ("s", "Yes – never opened. $30.")], unread=False, days_ago=1)
        convo("liam_o", "chair", [("b", "Is the office chair still around? I could pick it up Saturday.")], unread=True, days_ago=0)

        # ---- reviews (only from buyers who messaged – same rule the app enforces)
        reviews = [
            ("marcus_t", "pcc", 5, "Book was in better shape than described. Super friendly!"),
            ("aisha_k", "ti84", 5, "Calculator works perfectly, quick meetup."),
            ("sofia_r", "weygandt", 4, "Great book, a bit late to the meetup."),
            ("noah_b", "gaddis", 5, "Easy trade, would buy again."),
            ("olivia_w", "kotler", 4, "Fair price after a little haggling."),
            ("zara_h", "doet", 5, "Held it for me as promised. Thank you!"),
            ("emily_c", "learnsql", 5, "Brand new as promised."),
        ]
        for buyer, key, rating, comment in reviews:
            Review.objects.create(listing=listings[key], reviewer=users[buyer], rating=rating, comment=comment)

        # ---- favourites
        favs = {
            "priya_s": ["ti84", "lamp", "clrs", "tortora"],
            "emily_c": ["dbconcepts", "elmasri", "clrs", "headphones"],
            "marcus_t": ["doet", "chair"],
            "aisha_k": ["pcc", "stetho"],
            "noah_b": ["doet", "atbs", "chair"],
            "zara_h": ["doet", "lamp", "hoodie"],
            "liam_o": ["chair", "stewart"],
        }
        for user, keys in favs.items():
            for k in keys:
                if listings[k].seller != users[user]:
                    Favourite.objects.create(user=users[user], listing=listings[k])

        # ---- an open report for the moderation demo
        Report.objects.create(listing=listings["fridge"], reporter=users["aisha_k"], reason=Report.Reason.MISLEADING, details="Listed as a mini fridge on the noticeboard but this is a full-size fridge – check the description.")
        Report.objects.create(listing=listings["fridge"], reporter=users["daniel_n"], reason=Report.Reason.OTHER, details="Price seems high for a used fridge?")

        # ---- news articles (mini-CMS, edited in the admin)
        admin_user = User.objects.get(username=a_user)
        for i, (title, summary, body, codes, published) in enumerate(cat.ARTICLES):
            art = Article.objects.create(title=title, summary=summary, body=body, author=admin_user, is_published=published)
            art.courses.set([courses[c] for c in codes])
            Article.objects.filter(pk=art.pk).update(created_at=now - timedelta(days=2 + i * 5))

        self.stdout.write(self.style.SUCCESS(
            f"Seeded {Course.objects.count()} courses, {len(users)} students, {Listing.objects.count()} listings "
            f"({self.real} real photos, {self.generated} generated; downloaded {self.downloaded} now), "
            f"{Message.objects.count()} messages, {Review.objects.count()} reviews, {Favourite.objects.count()} favourites."
        ))
        self.stdout.write("\nDemo logins (username / password):")
        for s in cat.STUDENTS:
            self.stdout.write(f"  {s[0]:<11} {s[5]:<15} {s[1]} {s[2]}")
        self.stdout.write(f"  {cat.MODERATOR[0]:<11} {cat.MODERATOR[4]:<15} Moderator (staff, /admin/)")
        self.stdout.write(f"  {cat.ADMIN[0]:<11} {cat.ADMIN[2]:<15} Superuser (/admin/)")
