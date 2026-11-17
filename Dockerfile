# CampusSwap – runs the same on any machine with Docker.
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8000

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
# Static files are collected at build time and served by WhiteNoise.
RUN DJANGO_DEBUG=0 DJANGO_SECRET_KEY=build-only python manage.py collectstatic --noinput

EXPOSE 8000
# Default (single container): Gunicorn manages Uvicorn workers – HTTP, async views
# and WebSockets. docker-compose overrides the command for web (Daphne), worker and analytics.
CMD ["sh", "-c", "python manage.py migrate --noinput && gunicorn campusswap_site.asgi:application -k uvicorn_worker.UvicornWorker -w ${WEB_CONCURRENCY:-3} -b 0.0.0.0:${PORT}"]
