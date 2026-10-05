from django.apps import AppConfig


class MarketConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "market"

    def ready(self):
        from django.db.models.signals import post_migrate

        from .roles import ensure_moderators_group

        # Runs after every app migrates, so permissions from all apps (market, news) exist.
        post_migrate.connect(ensure_moderators_group, dispatch_uid="campusswap_moderators_group")

        from . import signals  # noqa: F401  (real-time, email and event hooks for messages)
