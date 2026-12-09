import os

from django.core.wsgi import get_wsgi_application

# Imposé : une vieille variable DJANGO_SETTINGS_MODULE ne doit pas pouvoir prendre le dessus.
os.environ["DJANGO_SETTINGS_MODULE"] = "beyondthewall.settings"
application = get_wsgi_application()
