#!/usr/bin/env bash
# Mise à jour sur le serveur : ./deploy/update.sh
set -euo pipefail
APP_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$APP_DIR"
unset DJANGO_SETTINGS_MODULE
set -a; source .env; set +a
VENV="${VIRTUAL_ENV_DIR:-$HOME/.virtualenvs/beyondthewall-2026}"
git pull --ff-only
"$VENV/bin/pip" install -q -r requirements.txt
"$VENV/bin/python" manage.py check --deploy --fail-level ERROR
"$VENV/bin/python" manage.py collectstatic --noinput --clear -v 0
supervisorctl restart beyondthewall
echo "Site mis à jour."
