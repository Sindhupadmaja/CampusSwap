"""
Week 8 – async views.

"About this book" on a listing page calls two Open Library APIs *at the same time*
with asyncio.gather, instead of one after the other. Run the site with Uvicorn
(`uvicorn campusswap_site.asgi:application --reload`) to serve it fully async;
it also works under `runserver`.
"""
import asyncio
import time

import httpx
from django.core.cache import cache
from django.http import JsonResponse

from .models import Listing

OPEN_LIBRARY = "https://openlibrary.org"
HEADERS = {"User-Agent": "CampusSwap student project (Django course)"}
TIMEOUT = httpx.Timeout(6.0)


async def _get_json(client, url, params=None):
    response = await client.get(url, params=params)
    response.raise_for_status()
    return response.json()


async def book_info(request, pk):
    listing = await Listing.objects.filter(pk=pk, is_hidden=False).afirst()
    if listing is None or not listing.isbn:
        return JsonResponse({"available": False, "reason": "no-isbn"})

    isbn = "".join(ch for ch in listing.isbn if ch.isdigit() or ch in "Xx")
    cache_key = f"book_info:{isbn}"
    cached = await cache.aget(cache_key)
    if cached:
        return JsonResponse({**cached, "cached": True})

    started = time.perf_counter()
    async with httpx.AsyncClient(timeout=TIMEOUT, headers=HEADERS, follow_redirects=True) as client:
        edition, search = await asyncio.gather(
            _get_json(client, f"{OPEN_LIBRARY}/isbn/{isbn}.json"),
            _get_json(
                client,
                f"{OPEN_LIBRARY}/search.json",
                {"isbn": isbn, "fields": "title,author_name,first_publish_year,edition_count,subject", "limit": 1},
            ),
            return_exceptions=True,  # one API failing doesn't break the other
        )
    elapsed_ms = round((time.perf_counter() - started) * 1000)

    edition = edition if isinstance(edition, dict) else {}
    doc = (search.get("docs") or [{}])[0] if isinstance(search, dict) else {}
    if not edition and not doc:
        return JsonResponse({"available": False, "reason": "unreachable", "ms": elapsed_ms})

    data = {
        "available": True,
        "title": edition.get("title") or doc.get("title") or listing.title,
        "authors": doc.get("author_name", [])[:3],
        "publishers": edition.get("publishers", [])[:2],
        "publish_date": edition.get("publish_date", ""),
        "pages": edition.get("number_of_pages"),
        "first_published": doc.get("first_publish_year"),
        "editions": doc.get("edition_count"),
        "subjects": doc.get("subject", [])[:5],
        "source_url": f"{OPEN_LIBRARY}/isbn/{isbn}",
        "requests": 2,
        "ms": elapsed_ms,
    }
    await cache.aset(cache_key, data, timeout=60 * 60 * 24)
    return JsonResponse({**data, "cached": False})
