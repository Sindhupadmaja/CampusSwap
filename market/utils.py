from functools import wraps
from urllib.parse import urlencode

from django.conf import settings
from django.contrib import messages
from django.http import JsonResponse
from django.shortcuts import redirect
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme

RECENT_KEY = "recently_viewed"


def safe_next(request, fallback="/"):
    """Where to send a guest back to after login. POST-only URLs fall back to the page they came from."""
    candidate = request.get_full_path() if request.method == "GET" else request.META.get("HTTP_REFERER", "")
    if candidate and url_has_allowed_host_and_scheme(candidate, allowed_hosts={request.get_host()}):
        return candidate
    return fallback


def member_required(action="do that"):
    """
    Like @login_required, but friendlier for guests: explains *why* they need an
    account and returns them to where they were afterwards.
    """

    def decorator(view):
        @wraps(view)
        def wrapper(request, *args, **kwargs):
            if request.user.is_authenticated:
                return view(request, *args, **kwargs)
            login_url = reverse(settings.LOGIN_URL)
            nxt = safe_next(request)
            url = f"{login_url}?{urlencode({'next': nxt})}"
            if request.headers.get("x-requested-with") == "XMLHttpRequest":
                return JsonResponse({"login_required": True, "login_url": url, "action": action}, status=401)
            messages.info(request, f"Members only: log in or create a free student account to {action}.")
            return redirect(url)

        return wrapper

    return decorator


def remember_viewed(request, listing_id):
    """Session-backed 'Recently viewed' strip – works for guests and members alike."""
    ids = [i for i in request.session.get(RECENT_KEY, []) if i != listing_id]
    ids.insert(0, listing_id)
    request.session[RECENT_KEY] = ids[: settings.RECENTLY_VIEWED_MAX]


def recently_viewed_ids(request, exclude=None):
    return [i for i in request.session.get(RECENT_KEY, []) if i != exclude]
