from django.conf import settings
from django.http import HttpResponsePermanentRedirect


class CanonicalHostMiddleware:
    """Redirige tout autre domaine accepté (gregoryfavre.ch, www.…) vers le domaine principal."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        canonical = settings.CANONICAL_HOST
        host = request.get_host().split(":")[0]
        if canonical and host not in (canonical, "localhost", "127.0.0.1"):
            return HttpResponsePermanentRedirect(f"https://{canonical}{request.get_full_path()}")
        return self.get_response(request)
