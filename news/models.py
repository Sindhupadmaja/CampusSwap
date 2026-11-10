from django.conf import settings
from django.db import models
from django.urls import reverse
from django.utils.text import slugify


class Article(models.Model):
    """A news post or guide written by staff in the admin (Week 6 mini-CMS)."""

    title = models.CharField(max_length=150)
    slug = models.SlugField(max_length=160, unique=True, help_text="Part of the web address. Filled in from the title.")
    summary = models.CharField(max_length=250, blank=True)
    body = models.TextField()
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name="articles")
    # Many-to-many: one article can be about several courses, and a course can have many articles.
    courses = models.ManyToManyField("market.Course", blank=True, related_name="articles")
    is_published = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)[:160]
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("news:detail", args=[self.slug])
