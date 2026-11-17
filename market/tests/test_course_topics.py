"""Tests for the features added for the course checklist (weeks 1–10)."""
import json
import uuid
from unittest import mock

from django.contrib.auth.models import Group
from django.core.cache import cache
from django.urls import reverse

from market import async_views
from market.models import Favourite, Listing, Report
from market.roles import MODERATOR_GROUP, ensure_moderators_group

from .helpers import CampusTestCase, User


class ThemeCookieTests(CampusTestCase):
    """Week 1 – cookies."""

    def test_toggle_sets_cookie_and_redirects_back(self):
        r = self.client.post(reverse("market:set_theme"), {"next": "/browse/"})
        self.assertRedirects(r, "/browse/", fetch_redirect_response=False)
        self.assertEqual(r.cookies["theme"].value, "dark")
        self.assertEqual(r.cookies["theme"]["max-age"], 60 * 60 * 24 * 365)

    def test_page_uses_cookie(self):
        self.client.cookies["theme"] = "dark"
        self.assertContains(self.client.get("/"), 'data-bs-theme="dark"')

    def test_bad_cookie_value_falls_back(self):
        self.client.cookies["theme"] = "<script>"
        self.assertContains(self.client.get("/"), 'data-bs-theme="light"')

    def test_get_not_allowed(self):
        self.assertEqual(self.client.get(reverse("market:set_theme")).status_code, 405)

    def test_open_redirect_blocked(self):
        r = self.client.post(reverse("market:set_theme"), {"next": "https://evil.example.com/"})
        self.assertEqual(r["Location"], "/")


class PermissionsAndDashboardTests(CampusTestCase):
    """Week 4 dashboard + week 5 permissions and groups."""

    def setUp(self):
        self.mod = User.objects.create_user("mod", "mod@college.ca", "x")
        self.mod.groups.add(ensure_moderators_group())

    def test_group_has_permissions(self):
        group = Group.objects.get(name=MODERATOR_GROUP)
        self.assertTrue(group.permissions.filter(codename="change_listing").exists())

    def test_student_gets_403(self):
        self.login(self.buyer)
        self.assertEqual(self.client.get(reverse("market:dashboard")).status_code, 403)

    def test_guest_redirected_to_login(self):
        self.assertEqual(self.client.get(reverse("market:dashboard")).status_code, 302)

    def test_moderator_sees_dashboard_with_stats(self):
        Report.objects.create(listing=self.listing, reporter=self.buyer, reason="SCAM")
        self.login(self.mod)
        r = self.client.get(reverse("market:dashboard"))
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.context["totals"]["active"], 1)
        self.assertEqual(r.context["today"]["listings"], 1)
        self.assertEqual(r.context["totals"]["open_reports"], 1)
        self.assertEqual(r.context["by_category"][0]["n"], 1)

    def test_navbar_link_only_for_moderators(self):
        self.login(self.buyer)
        self.assertNotContains(self.client.get("/"), reverse("market:dashboard"))
        self.login(self.mod)
        self.assertContains(self.client.get("/"), reverse("market:dashboard"))

    def test_moderator_can_hide_listing_student_cannot(self):
        url = reverse("market:moderate_listing", args=[self.listing.pk])
        self.login(self.buyer)
        self.assertEqual(self.client.post(url).status_code, 403)
        self.login(self.mod)
        self.client.post(url)
        self.listing.refresh_from_db()
        self.assertTrue(self.listing.is_hidden)
        # moderators can still open hidden listings
        self.assertEqual(self.client.get(self.listing.get_absolute_url()).status_code, 200)

    def test_moderator_tools_box_hidden_from_students(self):
        self.login(self.buyer)
        self.assertNotContains(self.client.get(self.listing.get_absolute_url()), "Moderator tools")
        self.login(self.mod)
        self.assertContains(self.client.get(self.listing.get_absolute_url()), "Moderator tools")


class DuplicateSafeSubmitTests(CampusTestCase):
    """Week 9 – the same Sell form submitted twice creates one listing."""

    def test_same_key_twice_creates_one_listing(self):
        self.login(self.seller)
        key = str(uuid.uuid4())
        data = {"title": "Calculus 8th", "category": "BOOK", "condition": "GOOD", "price": "30", "submit_key": key}
        r1 = self.client.post(reverse("market:listing_create"), data)
        r2 = self.client.post(reverse("market:listing_create"), data, follow=True)
        self.assertEqual(Listing.objects.filter(title="Calculus 8th").count(), 1)
        self.assertEqual(r1["Location"], Listing.objects.get(title="Calculus 8th").get_absolute_url())
        self.assertContains(r2, "already posted")

    def test_form_contains_fresh_key(self):
        self.login(self.seller)
        self.assertContains(self.client.get(reverse("market:listing_create")), 'name="submit_key"')


class HomeCacheTests(CampusTestCase):
    """Week 9 – cache."""

    def test_stats_cached(self):
        cache.clear()
        self.client.get("/")
        self.assertEqual(cache.get("home_stats")["listings"], 1)


class RestApiTests(CampusTestCase):
    """Week 7 – REST API and API permissions."""

    def test_public_list_and_search(self):
        r = self.client.get("/api/v1/listings/?q=comp1030")
        self.assertEqual(r.status_code, 200)
        data = r.json()
        self.assertEqual(data["count"], 1)
        self.assertEqual(data["results"][0]["course"], "COMP 1030")
        self.assertNotIn("email", json.dumps(data))

    def test_guest_cannot_create(self):
        r = self.client.post("/api/v1/listings/", {"title": "x", "price": 1}, content_type="application/json")
        self.assertIn(r.status_code, (401, 403))

    def test_member_creates_with_validation(self):
        self.client.force_login(self.buyer)
        bad = self.client.post("/api/v1/listings/", {"title": "ab", "price": -5}, content_type="application/json")
        self.assertEqual(bad.status_code, 400)
        self.assertIn("title", bad.json())
        ok = self.client.post(
            "/api/v1/listings/",
            {"title": "Learning SQL", "price": "25.00", "condition": "GOOD", "category": "BOOK", "course": "comp1030"},
            content_type="application/json",
        )
        self.assertEqual(ok.status_code, 201)
        self.assertEqual(ok.json()["seller"], "buyer")
        self.assertEqual(ok.json()["course"], "COMP 1030")

    def test_only_seller_can_update_or_delete(self):
        url = f"/api/v1/listings/{self.listing.pk}/"
        self.client.force_login(self.buyer)
        self.assertEqual(self.client.patch(url, {"price": "1"}, content_type="application/json").status_code, 403)
        self.assertEqual(self.client.delete(url).status_code, 403)
        self.client.force_login(self.seller)
        r = self.client.patch(url, {"price": "40.00"}, content_type="application/json")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["price"], "40.00")
        self.assertEqual(self.client.delete(url).status_code, 204)
        self.assertFalse(Listing.objects.filter(pk=self.listing.pk).exists())

    def test_hidden_listing_404(self):
        Listing.objects.filter(pk=self.listing.pk).update(is_hidden=True)
        self.assertEqual(self.client.get(f"/api/v1/listings/{self.listing.pk}/").status_code, 404)

    def test_courses_and_root(self):
        self.assertEqual(self.client.get("/api/v1/courses/").json()[0]["available"], 1)
        self.assertIn("listings", self.client.get("/api/v1/").json())


class GraphQLTests(CampusTestCase):
    """Week 7 – GraphQL."""

    def gql(self, query):
        return self.client.post("/graphql/", {"query": query}, content_type="application/json").json()

    def test_query_listings(self):
        data = self.gql('{ listings(search: "comp1030") { title price course { code } seller { username } } }')
        self.assertEqual(data["data"]["listings"][0]["course"]["code"], "COMP 1030")
        self.assertEqual(data["data"]["listings"][0]["price"], 45.0)

    def test_email_not_exposed(self):
        data = self.gql("{ listings { seller { email } } }")
        self.assertIn("errors", data)

    def test_mutation_needs_login(self):
        q = 'mutation { toggleFavourite(listingId: %d) { saved } }' % self.listing.pk
        self.assertIn("errors", self.gql(q))
        self.client.force_login(self.buyer)
        self.assertTrue(self.gql(q)["data"]["toggleFavourite"]["saved"])
        self.assertTrue(Favourite.objects.filter(user=self.buyer, listing=self.listing).exists())


class AsyncBookInfoTests(CampusTestCase):
    """Week 8 – async view calling two APIs at once."""

    def setUp(self):
        cache.clear()

    async def _fake_get_json(self, client, url, params=None):
        if "/isbn/" in url:
            return {"title": "Starting Out with Python", "publishers": ["Pearson"], "number_of_pages": 640}
        return {"docs": [{"author_name": ["Tony Gaddis"], "first_publish_year": 2008, "edition_count": 12}]}

    def test_combines_both_apis(self):
        with mock.patch.object(async_views, "_get_json", self._fake_get_json):
            r = self.client.get(reverse("market:book_info", args=[self.listing.pk]))
        data = r.json()
        self.assertTrue(data["available"])
        self.assertEqual(data["pages"], 640)
        self.assertEqual(data["authors"], ["Tony Gaddis"])
        self.assertEqual(data["requests"], 2)

    def test_second_call_is_cached(self):
        with mock.patch.object(async_views, "_get_json", self._fake_get_json):
            self.client.get(reverse("market:book_info", args=[self.listing.pk]))
        with mock.patch.object(async_views, "_get_json", side_effect=AssertionError("should not be called")):
            self.assertTrue(self.client.get(reverse("market:book_info", args=[self.listing.pk])).json()["cached"])

    def test_api_down_is_graceful(self):
        async def boom(*a, **k):
            raise OSError("offline")

        with mock.patch.object(async_views, "_get_json", boom):
            data = self.client.get(reverse("market:book_info", args=[self.listing.pk])).json()
        self.assertFalse(data["available"])

    def test_no_isbn(self):
        l = Listing.objects.create(seller=self.seller, title="Lamp", price=5)
        self.assertFalse(self.client.get(reverse("market:book_info", args=[l.pk])).json()["available"])


class ErrorPageTests(CampusTestCase):
    """Week 1 – status codes and custom error pages."""

    def test_404_page(self):
        r = self.client.get("/listings/999999/")
        self.assertEqual(r.status_code, 404)
        self.assertTemplateUsed(r, "404.html")

    def test_500_template_renders_without_context(self):
        from django.template.loader import render_to_string

        self.assertIn("Something went wrong", render_to_string("500.html"))
