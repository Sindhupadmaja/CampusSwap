"""
Week 9-II – Celery app. Start a worker (with RabbitMQ running) using:
    celery -A campusswap_site worker -l info
"""
import os

from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "campusswap_site.settings")

app = Celery("campusswap")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()
