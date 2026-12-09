from django.urls import path

from contact.views import ContactView, challenge

from .views import PageView

urlpatterns = [
    path("", PageView.as_view(page="home", lang="fr"), name="fr_home"),
    path("collectivites/", PageView.as_view(page="collectivites", lang="fr"), name="fr_collectivites"),
    path("projets/", PageView.as_view(page="projets", lang="fr"), name="fr_projets"),
    path("parcours/", PageView.as_view(page="parcours", lang="fr"), name="fr_parcours"),
    path("contact/", ContactView.as_view(lang="fr"), name="fr_contact"),
    path("contact/defi/", challenge, name="altcha_challenge"),
    path("en/", PageView.as_view(page="home", lang="en"), name="en_home"),
    path("en/municipalities/", PageView.as_view(page="collectivites", lang="en"), name="en_collectivites"),
    path("en/projects/", PageView.as_view(page="projets", lang="en"), name="en_projets"),
    path("en/experience/", PageView.as_view(page="parcours", lang="en"), name="en_parcours"),
    path("en/contact/", ContactView.as_view(lang="en"), name="en_contact"),
]
