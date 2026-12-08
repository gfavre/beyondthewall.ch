FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
# collectstatic n'a besoin d'aucun secret réel
RUN DJANGO_SECRET_KEY=build CONTACT_EMAIL=build@example.com DEFAULT_FROM_EMAIL=build@example.com \
    python manage.py collectstatic --noinput

RUN useradd --create-home app
USER app

EXPOSE 8000
CMD ["gunicorn", "beyondthewall.wsgi", "--bind", "0.0.0.0:8000", "--workers", "2", "--access-logfile", "-"]
