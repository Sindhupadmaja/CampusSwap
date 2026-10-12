from django.conf import settings
from django.db import models
from django.db.models import Avg, Count
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.urls import reverse


class Program(models.TextChoices):
    COMPUTER_PROGRAMMING = "CP", "Computer Programming"
    BUSINESS = "BUS", "Business Administration"
    HEALTH = "HLTH", "Health Sciences"
    ENGINEERING = "ENG", "Engineering Technology"
    DESIGN = "DES", "Graphic Design"
    GENERAL = "GAS", "General Arts & Science"


class Profile(models.Model):
    """Extends Django's built-in User with student details (1:1)."""

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile")
    program = models.CharField(max_length=5, choices=Program.choices, blank=True)
    photo = models.ImageField(upload_to="profiles/", blank=True)
    bio = models.TextField(max_length=300, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Profile of {self.user.username}"

    def get_absolute_url(self):
        return reverse("accounts:profile", args=[self.user.username])

    @property
    def display_name(self):
        return self.user.get_full_name() or self.user.username

    @property
    def initials(self):
        u = self.user
        if u.first_name or u.last_name:
            return ((u.first_name[:1]) + (u.last_name[:1])).upper()
        return u.username[:2].upper()

    def rating_summary(self):
        """Average star rating across every review left on this seller's listings."""
        from market.models import Review

        data = Review.objects.filter(listing__seller=self.user).aggregate(avg=Avg("rating"), count=Count("id"))
        avg = data["avg"]
        return {"avg": round(avg, 1) if avg is not None else None, "count": data["count"]}


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def ensure_profile(sender, instance, created, **kwargs):
    """Every user (including superusers made on the CLI) always has a Profile."""
    if created:
        Profile.objects.get_or_create(user=instance)
