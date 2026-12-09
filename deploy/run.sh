#!/usr/bin/env bash
# Lancé par supervisor. Les secrets viennent du fichier .env (jamais commité),
# pas de la conf supervisor.
set -euo pipefail
APP_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$APP_DIR"
unset DJANGO_SETTINGS_MODULE
set -a
source "$APP_DIR/.env"
set +a
exec "${VIRTUAL_ENV_DIR:-$HOME/.virtualenvs/beyondthewall-2026}/bin/gunicorn" beyondthewall.wsgi \
    --bind "${GUNICORN_BIND:-127.0.0.1:13371}" \
    --workers "${GUNICORN_WORKERS:-2}" \
    --access-logfile - \
    --error-logfile -
