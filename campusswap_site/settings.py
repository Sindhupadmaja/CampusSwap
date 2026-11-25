"""
Django settings for CampusSwap.

Defaults are tuned for a local classroom demo (SQLite, console email,
DEBUG on). Real values come from environment variables, or from a `.env`
file in the project folder (copy `.env.example` to `.env`). The secret key
and debug setting are never hard-coded for production.
"""
import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent

# Week 10 – environment config: read KEY=value pairs from .env (ignored by Git).
load_dotenv(BASE_DIR / ".env")


def env_bool(name, default):
    return os.environ.get(name, "1" if default else "0").strip().lower() in ("1", "true", "yes", "on")


SECRET_KEY = os.environ.get(
    "DJANGO_SECRET_KEY",
    "dev-only-campusswap-key-change-me-before-deploying-0a9f8e7d6c5b4a",
)
DEBUG = env_bool("DJANGO_DEBUG", True)
ALLOWED_HOSTS = [h.strip() for h in os.environ.get("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1,[::1],testserver").split(",") if h.strip()]
CSRF_TRUSTED_ORIGINS = [f"https://{h}" for h in ALLOWED_HOSTS if h not in ("localhost", "127.0.0.1", "[::1]", "testserver")]
CSRF_TRUSTED_ORIGINS += [o.strip() for o in os.environ.get("CSRF_TRUSTED_ORIGINS", "").split(",") if o.strip()]

INSTALLED_APPS = [
    "daphne",  # Week 8 – makes `runserver` an ASGI server that also speaks WebSockets
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.humanize",
    # Third-party
    "rest_framework",
    "graphene_django",
    "channels",
    # Local apps
    "accounts.apps.AccountsConfig",
    "market.apps.MarketConfig",
    "news.apps.NewsConfig",
    "analytics.apps.AnalyticsConfig",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "campusswap_site.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "market.context_processors.navbar",
                "market.context_processors.theme",
            ],
        },
    },
]

WSGI_APPLICATION = "campusswap_site.wsgi.application"
ASGI_APPLICATION = "campusswap_site.asgi.application"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}
# Horizontal scaling: several web containers must share ONE database, so
# docker-compose sets POSTGRES_HOST and every replica talks to the same Postgres.
if os.environ.get("POSTGRES_HOST"):
    DATABASES["default"] = {
        "ENGINE": "django.db.backends.postgresql",
        "HOST": os.environ["POSTGRES_HOST"],
        "PORT": os.environ.get("POSTGRES_PORT", "5432"),
        "NAME": os.environ.get("POSTGRES_DB", "campusswap"),
        "USER": os.environ.get("POSTGRES_USER", "campusswap"),
        "PASSWORD": os.environ.get("POSTGRES_PASSWORD", ""),
        "CONN_MAX_AGE": 60,
    }

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator", "OPTIONS": {"min_length": 8}},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# Log in with either username or student email.
AUTHENTICATION_BACKENDS = [
    "accounts.backends.UsernameOrEmailBackend",
]

LOGIN_URL = "accounts:login"
LOGIN_REDIRECT_URL = "market:home"
LOGOUT_REDIRECT_URL = "market:home"

LANGUAGE_CODE = "en-ca"
TIME_ZONE = "America/Toronto"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"
STATIC_ROOT.mkdir(exist_ok=True)  # avoids a WhiteNoise warning before the first collectstatic

# WhiteNoise serves static files under Gunicorn/Uvicorn too (no separate web server needed).
WHITENOISE_USE_FINDERS = DEBUG
WHITENOISE_MANIFEST_STRICT = False  # a missing .map file should never break a deploy
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {
        "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"
        if DEBUG
        else "whitenoise.storage.CompressedManifestStaticFilesStorage"
    },
}

MEDIA_URL = "media/"
MEDIA_ROOT = BASE_DIR / "media"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# Password-reset emails print to the terminal during the demo.
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"
DEFAULT_FROM_EMAIL = "CampusSwap <no-reply@campusswap.local>"

# Messages framework -> Bootstrap alert classes
from django.contrib.messages import constants as message_constants  # noqa: E402

MESSAGE_TAGS = {message_constants.ERROR: "danger"}

# ---- CampusSwap rules ---------------------------------------------------
# "Student-only": sign-up requires an email ending in one of these.
# Put your college's domain first, e.g. ("georgebrown.ca",).
STUDENT_EMAIL_DOMAINS = tuple(
    d.strip().lower()
    for d in os.environ.get("CAMPUSSWAP_EMAIL_DOMAINS", ".ca,.edu").split(",")
    if d.strip()
)
MAX_LISTING_PHOTOS = 5
MAX_PHOTO_MB = 5
LISTINGS_PER_PAGE = 12
RECENTLY_VIEWED_MAX = 8
# Listings with this many open reports are hidden automatically until an admin reviews them.
AUTO_HIDE_REPORT_THRESHOLD = 3

FILE_UPLOAD_MAX_MEMORY_SIZE = 5 * 1024 * 1024
DATA_UPLOAD_MAX_MEMORY_SIZE = 30 * 1024 * 1024

# ---- Week 9 – cache -------------------------------------------------------
# Local memory by default. Set REDIS_URL (e.g. redis://localhost:6379/0) to use a
# shared Redis cache – then every app instance sees the same cache and sessions.
if os.environ.get("REDIS_URL"):
    CACHES = {"default": {"BACKEND": "django.core.cache.backends.redis.RedisCache", "LOCATION": os.environ["REDIS_URL"]}}
    SESSION_ENGINE = "django.contrib.sessions.backends.cached_db"
else:
    CACHES = {"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache", "LOCATION": "campusswap"}}

# ---- Week 7 – REST API (Django REST Framework) ------------------------------
REST_FRAMEWORK = {
    # Safe default: changing data needs a login. Public views opt in to AllowAny.
    "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.IsAuthenticated"],
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework.authentication.SessionAuthentication",
        "rest_framework.authentication.BasicAuthentication",
    ],
    "DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.PageNumberPagination",
    "PAGE_SIZE": 10,
}

# ---- Week 7 – GraphQL (Graphene) ----------------------------------------------
GRAPHENE = {"SCHEMA": "market.schema.schema"}

# ---- Week 1 – HTTPS / production security -----------------------------------
if not DEBUG:
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")  # a proxy in front handles HTTPS
    SECURE_SSL_REDIRECT = env_bool("DJANGO_SECURE_SSL_REDIRECT", True)
    # Both stay on in real deployments; the local docker stack runs over plain http.
    SESSION_COOKIE_SECURE = CSRF_COOKIE_SECURE = env_bool("DJANGO_SECURE_COOKIES", True)
    SECURE_HSTS_SECONDS = 60 * 60 * 24 * 7
    SECURE_CONTENT_TYPE_NOSNIFF = True

# ---- Week 9-II – real-time features (Django Channels / WebSockets) ---------------
# In memory for one process (runserver). With REDIS_URL, every app instance shares
# one channel layer, so a message sent on one server reaches users on the others.
if os.environ.get("REDIS_URL"):
    CHANNEL_LAYERS = {"default": {"BACKEND": "channels_redis.core.RedisChannelLayer", "CONFIG": {"hosts": [os.environ["REDIS_URL"]]}}}
else:
    CHANNEL_LAYERS = {"default": {"BACKEND": "channels.layers.InMemoryChannelLayer"}}

# ---- Week 9-II – background tasks (Celery + RabbitMQ) -------------------------
# With CELERY_BROKER_URL (e.g. amqp://guest:guest@localhost:5672//) tasks go to a
# worker process. Without it, tasks run straight away in the web process so the
# site still works on a laptop with nothing else installed.
CELERY_BROKER_URL = os.environ.get("CELERY_BROKER_URL", "")
CELERY_TASK_ALWAYS_EAGER = not CELERY_BROKER_URL
CELERY_TASK_EAGER_PROPAGATES = False
CELERY_RESULT_BACKEND = os.environ.get("CELERY_RESULT_BACKEND") or None
CELERY_TASK_IGNORE_RESULT = not CELERY_RESULT_BACKEND
CELERY_TIMEZONE = TIME_ZONE

# ---- Week 9-II – event stream (Kafka) -------------------------------------------
# With KAFKA_BOOTSTRAP_SERVERS (e.g. localhost:9092) events go to a Kafka topic and the
# `consume_events` command reads them. Without it, events are kept in the database
# (an "outbox") and the same command processes them, so the analytics still work.
KAFKA_BOOTSTRAP_SERVERS = os.environ.get("KAFKA_BOOTSTRAP_SERVERS", "")
KAFKA_EVENTS_TOPIC = os.environ.get("KAFKA_EVENTS_TOPIC", "campusswap-events")
