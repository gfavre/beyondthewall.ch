#!/usr/bin/env bash
# Mise à jour sur le serveur : ./deploy/update.sh
set -euo pipefail
APP_DIR="$(cd "$(dirname "$0")/.." && pwd)"
VENV="${VIRTUAL_ENV_DIR:-$HOME/.virtualenvs/beyondthewall}"
cd "$APP_DIR"
git pull --ff-only
"$VENV/bin/pip" install -q -r requirements.txt
set -a; source .env; set +a
"$VENV/bin/python" manage.py check --deploy --fail-level ERROR
"$VENV/bin/python" manage.py collectstatic --noinput --clear -v 0
supervisorctl restart beyondthewall
echo "Site mis à jour."
