"""
Download the real sample images once, so the demo works offline afterwards.

    python manage.py fetch_seed_images                   # download from Open Library + Wikimedia Commons
    python manage.py fetch_seed_images --from-bundle FILE  # or import campusswap_seed_images.json

Images are resized (max 900 px) and cached in market/seed_images/<key>.jpg.
"""
import base64
import io
import json
import time
import urllib.request
from pathlib import Path

from django.core.management.base import BaseCommand
from PIL import Image

from market import seed_catalog as cat

CACHE = Path(__file__).resolve().parents[2] / "seed_images"
UA = "CampusSwap-student-project/1.0 (educational demo; Django)"


def save_jpeg(raw: bytes, dest: Path, max_side=900):
    img = Image.open(io.BytesIO(raw))
    img = img.convert("RGB")
    img.thumbnail((max_side, max_side))
    if img.width < 60 or img.height < 60:
        raise ValueError("image too small (probably a placeholder)")
    dest.parent.mkdir(parents=True, exist_ok=True)
    img.save(dest, "JPEG", quality=86, optimize=True)


def download(url, timeout=25):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def all_sources():
    for b in cat.BOOKS:
        yield b[0], cat.cover_url(b[5])
    for it in cat.ITEMS:
        yield it[0], cat.commons_url(it[1])


class Command(BaseCommand):
    help = "Download/cached real book covers and Commons photos for the demo data."

    def add_arguments(self, parser):
        parser.add_argument("--from-bundle", help="Path to campusswap_seed_images.json exported from the browser.")
        parser.add_argument("--force", action="store_true", help="Re-download images already cached.")

    def handle(self, *args, **opts):
        CACHE.mkdir(exist_ok=True)
        if opts["from_bundle"]:
            return self.import_bundle(Path(opts["from_bundle"]).expanduser())
        ok = skipped = failed = 0
        for key, url in all_sources():
            dest = CACHE / f"{key}.jpg"
            if dest.exists() and not opts["force"]:
                skipped += 1
                continue
            try:
                save_jpeg(download(url), dest)
                ok += 1
                self.stdout.write(f"  ✓ {key}")
                time.sleep(0.3)  # be polite to free APIs
            except Exception as e:  # noqa: BLE001
                failed += 1
                self.stderr.write(f"  ✗ {key}: {e}")
        self.stdout.write(self.style.SUCCESS(f"Downloaded {ok}, already cached {skipped}, failed {failed}. Cache: {CACHE}"))
        if failed:
            self.stdout.write("Missing images fall back to generated covers – the demo still works.")

    def import_bundle(self, path):
        data = json.loads(path.read_text(encoding="utf-8"))
        by_isbn = {b[4]: b[0] for b in cat.BOOKS}
        by_file = {"File:" + it[1]: it[0] for it in cat.ITEMS}
        n = 0
        for b in data.get("books", []):
            key = by_isbn.get(b.get("isbn"))
            if key:
                save_jpeg(base64.b64decode(b["jpg"]), CACHE / f"{key}.jpg")
                n += 1
        for it in data.get("items", []):
            key = by_file.get(it.get("file"))
            if key:
                save_jpeg(base64.b64decode(it["jpg"]), CACHE / f"{key}.jpg")
                n += 1
        self.stdout.write(self.style.SUCCESS(f"Imported {n} images into {CACHE}"))
