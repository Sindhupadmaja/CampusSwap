from django.test import TestCase
from django.urls import reverse

from accounts.models import Program
from market.models import Course
from news.models import Article
from django.contrib.auth import get_user_model

User = get_user_model()


class NewsTests(TestCase):
    """Week 2 multiple apps + week 6 mini-CMS."""

    @classmethod
    def setUpTestData(cls):
        cls.course = Course.objects.create(code="COMP 1030", name="Intro", program=Program.COMPUTER_PROGRAMMING)
        cls.pub = Article.objects.create(title="Safe meetup spots", body="word " * 60, is_published=True)
        cls.pub.courses.add(cls.course)
        cls.draft = Article.objects.create(title="Secret draft", body="tbd", is_published=False)

    def test_slug_made_from_title(self):
        self.assertEqual(self.pub.slug, "safe-meetup-spots")

    def test_list_shows_only_published_and_truncates(self):
        r = self.client.get(reverse("news:list"))
        self.assertContains(r, "Safe meetup spots")
        self.assertNotContains(r, "Secret draft")
        self.assertContains(r, "word …")  # truncatewords

    def test_detail_and_many_to_many(self):
        r = self.client.get(self.pub.get_absolute_url())
        self.assertContains(r, "COMP 1030")
        self.assertEqual(list(self.course.articles.all()), [self.pub])

    def test_draft_hidden_from_public_visible_to_staff(self):
        self.assertEqual(self.client.get(self.draft.get_absolute_url()).status_code, 404)
        staff = User.objects.create_user("ed", "ed@college.ca", "x", is_staff=True)
        self.client.force_login(staff)
        self.assertContains(self.client.get(self.draft.get_absolute_url()), "Draft")

    def test_admin_lists_articles(self):
        admin = User.objects.create_superuser("boss", "b@college.ca", "x")
        self.client.force_login(admin)
        self.assertEqual(self.client.get("/admin/news/article/").status_code, 200)
