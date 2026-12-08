from django.urls import include, path
from django.views.generic import RedirectView

from pages.views import SitemapView, TextView, VCardView

urlpatterns = [
    path("", include("pages.urls")),
    path("vcard-Gregory-Favre.vcf", VCardView.as_view(), name="vcard"),
    path("robots.txt", TextView.as_view(template_name="robots.txt"), name="robots"),
    path("humans.txt", TextView.as_view(template_name="humans.txt")),
    path("sitemap.xml", SitemapView.as_view(), name="sitemap"),
    path("favicon.ico", RedirectView.as_view(url="/static/img/favicon.ico", permanent=True)),
    # Anciennes adresses
    path("contact/sent/", RedirectView.as_view(pattern_name="fr_contact", permanent=True)),
    path("static/resume-Gregory-Favre.pdf", RedirectView.as_view(url="/static/docs/Gregory_Favre_CV.pdf", permanent=True)),
    path("static/Gregory.Favre-resume-2022.pdf", RedirectView.as_view(url="/static/docs/Gregory_Favre_CV.pdf", permanent=True)),
]

handler404 = "pages.views.page_not_found"
