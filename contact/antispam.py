"""Protection anti-robots du formulaire, sans service externe.

Trois barrières, toutes calculées sur ce serveur :
- ALTCHA : le navigateur résout une petite énigme cryptographique (preuve de travail)
  signée par le site ; le serveur vérifie la réponse et refuse qu'elle serve deux fois ;
- un délai minimum entre l'affichage du formulaire et son envoi ;
- un nombre limité de messages par adresse IP et par heure.
Le champ piège (honeypot) du formulaire reste en place en plus.
"""

import datetime
import hashlib

import altcha
from django.conf import settings
from django.core import signing
from django.core.cache import cache

CHALLENGE_LIFETIME = datetime.timedelta(minutes=30)
TOKEN_SALT = "contact.form-token"


def _hmac_secret():
    explicit = getattr(settings, "ALTCHA_HMAC_KEY", "")
    if explicit:
        return explicit
    return hashlib.sha256(f"altcha:{settings.SECRET_KEY}".encode()).hexdigest()


def new_challenge():
    challenge = altcha.create_challenge(
        algorithm="PBKDF2/SHA-256",
        cost=settings.ALTCHA_COST,
        expires_at=datetime.datetime.now(datetime.timezone.utc) + CHALLENGE_LIFETIME,
        hmac_secret=_hmac_secret(),
    )
    return challenge.to_dict()


def verify_altcha(payload):
    """Vrai si la réponse est valide, non expirée et jamais utilisée."""
    if not payload:
        return False
    try:
        result = altcha.verify_solution(payload, _hmac_secret())
    except Exception:
        return False
    if not result.verified:
        return False
    # Une réponse valide ne sert qu'une fois.
    key = "altcha-used:" + hashlib.sha256(payload.encode()).hexdigest()
    return cache.add(key, 1, timeout=int(CHALLENGE_LIFETIME.total_seconds()) + 60)


def form_token():
    """Jeton signé contenant l'heure d'affichage du formulaire."""
    return signing.TimestampSigner(salt=TOKEN_SALT).sign("contact")


def submitted_too_fast(token):
    """Vrai si le formulaire est renvoyé trop vite (ou sans jeton valide)."""
    signer = signing.TimestampSigner(salt=TOKEN_SALT)
    try:
        signer.unsign(token, max_age=datetime.timedelta(days=1))
    except (signing.BadSignature, TypeError):
        return True
    try:
        signer.unsign(token, max_age=settings.CONTACT_MIN_SECONDS)
    except signing.SignatureExpired:
        return False  # assez de temps s'est écoulé
    return True


def client_ip(request):
    # Derrière le proxy de l'hébergeur, l'adresse réelle est la dernière ajoutée.
    forwarded = request.META.get("HTTP_X_FORWARDED_FOR", "")
    if forwarded:
        return forwarded.split(",")[-1].strip()
    return request.META.get("REMOTE_ADDR", "")


def rate_limited(request):
    """Compte un envoi pour cette adresse ; vrai si la limite horaire est dépassée."""
    key = "contact-rate:" + hashlib.sha256(client_ip(request).encode()).hexdigest()
    if cache.add(key, 1, timeout=3600):
        return False
    try:
        count = cache.incr(key)
    except ValueError:
        cache.set(key, 1, timeout=3600)
        return False
    return count > settings.CONTACT_RATE_LIMIT
