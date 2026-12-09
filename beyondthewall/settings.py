"""Réglages de beyondthewall.ch.

Tout ce qui change entre le poste de développement et la production passe par
des variables d'environnement (voir .env.example).
"""

import os
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured

BASE_DIR = Path(__file__).resolve().parent.parent


def env(name, default=None, required=False):
    value = os.environ.get(name, default)
    if required and not value:
        raise ImproperlyConfigured(f"La variable d'environnement {name} est obligatoire.")
    return value


def env_bool(name, default=False):
    return str(os.environ.get(name, default)).lower() in {"1", "true", "yes", "on"}


def env_list(name, default=""):
    return [item.strip() for item in os.environ.get(name, default).split(",") if item.strip()]


DEBUG = env_bool("DJANGO_DEBUG", False)
SECRET_KEY = env("DJANGO_SECRET_KEY", "dev-only-not-secret" if DEBUG else None, required=not DEBUG)
ALLOWED_HOSTS = env_list("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1" if DEBUG else "")
CSRF_TRUSTED_ORIGINS = env_list("DJANGO_CSRF_TRUSTED_ORIGINS")
# Domaine principal : les autres domaines (gregoryfavre.ch, www.) y sont redirigés.
CANONICAL_HOST = env("DJANGO_CANONICAL_HOST", "")

INSTALLED_APPS = [
    "django.contrib.staticfiles",
    "pages",
    "contact",
]

MIDDLEWARE = [
    "pages.middleware.CanonicalHostMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "beyondthewall.urls"
WSGI_APPLICATION = "beyondthewall.wsgi.application"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "pages.context_processors.site",
            ],
            "builtins": ["django.templatetags.static"],
        },
    },
]

# Le site n'a pas de base de données : pas de comptes, pas d'administration,
# les messages du formulaire partent par e-mail.
DATABASES = {}

LANGUAGE_CODE = "fr-ch"
LANGUAGES = [("fr", "Français"), ("en", "English")]
TIME_ZONE = "Europe/Zurich"
USE_I18N = True
USE_TZ = True

STATIC_URL = "/static/"
STATIC_ROOT = Path(env("DJANGO_STATIC_ROOT", str(BASE_DIR / "staticfiles")))
STATICFILES_DIRS = [BASE_DIR / "static"]
STORAGES = {
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage"
        if not DEBUG
        else "django.contrib.staticfiles.storage.StaticFilesStorage",
    },
}

# E-mail via Postmark (SMTP) : utilisateur et mot de passe = jeton « Server API token ».
# L'expéditeur (DEFAULT_FROM_EMAIL) doit être une signature ou un domaine vérifié chez Postmark.
EMAIL_BACKEND = env(
    "DJANGO_EMAIL_BACKEND",
    "django.core.mail.backends.console.EmailBackend" if DEBUG else "django.core.mail.backends.smtp.EmailBackend",
)
EMAIL_HOST = env("EMAIL_HOST", "smtp.postmarkapp.com")
EMAIL_PORT = int(env("EMAIL_PORT", "587"))
POSTMARK_SERVER_TOKEN = env("POSTMARK_SERVER_TOKEN", "")
EMAIL_HOST_USER = env("EMAIL_HOST_USER", POSTMARK_SERVER_TOKEN)
EMAIL_HOST_PASSWORD = env("EMAIL_HOST_PASSWORD", POSTMARK_SERVER_TOKEN)
EMAIL_USE_TLS = env_bool("EMAIL_USE_TLS", True)
EMAIL_TIMEOUT = 15
DEFAULT_FROM_EMAIL = env("DEFAULT_FROM_EMAIL", "webmaster@localhost" if DEBUG else None, required=not DEBUG)
SERVER_EMAIL = DEFAULT_FROM_EMAIL
# Adresse affichée sur le site et destinataire du formulaire.
CONTACT_EMAIL = env("CONTACT_EMAIL", "contact@example.com" if DEBUG else None, required=not DEBUG)
CONTACT_RECIPIENTS = env_list("CONTACT_RECIPIENTS") or [CONTACT_EMAIL]

# Anti-robots du formulaire (voir contact/antispam.py)
ALTCHA_HMAC_KEY = env("ALTCHA_HMAC_KEY", "")  # facultatif : dérivé de SECRET_KEY sinon
ALTCHA_COST = int(env("ALTCHA_COST", "5000"))
CONTACT_MIN_SECONDS = int(env("CONTACT_MIN_SECONDS", "3"))
CONTACT_RATE_LIMIT = int(env("CONTACT_RATE_LIMIT", "5"))  # messages par heure et par adresse

# Cache sur disque, partagé entre les processus gunicorn (anti-rejeu, limite d'envoi).
CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.filebased.FileBasedCache",
        "LOCATION": env("DJANGO_CACHE_DIR", str(BASE_DIR / ".cache")),
    }
}

# Sécurité en production (le site est derrière un proxy HTTPS).
if not DEBUG:
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    # À activer seulement si le proxy transmet X-Forwarded-Proto (sinon boucle de redirection).
    SECURE_SSL_REDIRECT = env_bool("DJANGO_SECURE_SSL_REDIRECT", False)
    SECURE_HSTS_SECONDS = int(env("DJANGO_HSTS_SECONDS", "31536000"))
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
SECURE_REFERRER_POLICY = "strict-origin-when-cross-origin"
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = "DENY"

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {"console": {"class": "logging.StreamHandler"}},
    "root": {"handlers": ["console"], "level": "INFO"},
}
