import altcha
from django.core import mail
from django.core.cache import cache
from django.test import SimpleTestCase, override_settings
from django.urls import reverse

PAGES = ["home", "collectivites", "projets", "parcours", "contact"]

TEST_SETTINGS = {
    "EMAIL_BACKEND": "django.core.mail.backends.locmem.EmailBackend",
    "CONTACT_EMAIL": "contact@example.com",
    "CONTACT_RECIPIENTS": ["contact@example.com"],
    "STORAGES": {"staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"}},
    "SECURE_SSL_REDIRECT": False,
    "ALLOWED_HOSTS": ["testserver"],
    "CACHES": {"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache"}},
    "ALTCHA_COST": 1,
    "CONTACT_MIN_SECONDS": 0,
    "CONTACT_RATE_LIMIT": 5,
}


def solved_altcha(client):
    """Demande une énigme au site et la résout, comme le ferait le navigateur."""
    data = client.get(reverse("altcha_challenge")).json()
    challenge = altcha.Challenge.from_dict(data)
    solution = altcha.solve_challenge(challenge)
    return altcha.Payload(challenge, solution).to_base64()


def form_token(client, lang="fr"):
    return client.get(reverse(f"{lang}_contact")).context["form_token"]


@override_settings(**TEST_SETTINGS)
class PagesTests(SimpleTestCase):
    def test_all_pages_render_in_both_languages(self):
        for lang in ("fr", "en"):
            for page in PAGES:
                with self.subTest(lang=lang, page=page):
                    response = self.client.get(reverse(f"{lang}_{page}"))
                    self.assertEqual(response.status_code, 200)
                    self.assertContains(response, f'<html lang="{lang}">')
                    self.assertContains(response, 'hreflang="en"')
                    self.assertNotContains(response, "/_blob/")
                    self.assertNotContains(response, "googleapis")

    def test_language_switch_points_to_same_page(self):
        response = self.client.get(reverse("fr_parcours"))
        self.assertContains(response, f'href="{reverse("en_parcours")}" lang="en"')
        response = self.client.get(reverse("en_parcours"))
        self.assertContains(response, f'href="{reverse("fr_parcours")}" lang="fr"')

    def test_cv_links(self):
        self.assertContains(self.client.get(reverse("fr_parcours")), "docs/Gregory_Favre_CV.pdf")
        self.assertContains(self.client.get(reverse("en_parcours")), "docs/Gregory_Favre_Resume.pdf")

    def test_text_files(self):
        self.assertEqual(self.client.get("/robots.txt")["Content-Type"], "text/plain; charset=utf-8")
        response = self.client.get(reverse("sitemap"))
        self.assertContains(response, "/en/municipalities/")
        vcard = self.client.get(reverse("vcard"))
        self.assertEqual(vcard["Content-Type"], "text/vcard; charset=utf-8")
        self.assertContains(vcard, "contact@example.com")

    def test_404_is_branded(self):
        response = self.client.get("/en/nope/")
        self.assertEqual(response.status_code, 404)
        self.assertContains(response, "other side of the wall", status_code=404)

    def test_old_urls_redirect(self):
        self.assertRedirects(self.client.get("/contact/sent/"), reverse("fr_contact"), status_code=301)


@override_settings(**TEST_SETTINGS)
class ContactFormTests(SimpleTestCase):
    def setUp(self):
        cache.clear()

    def post(self, lang="fr", **overrides):
        data = {**self.valid, "altcha": solved_altcha(self.client), "jeton": form_token(self.client, lang)}
        data.update(overrides)
        return self.client.post(reverse(f"{lang}_contact"), data)

    valid = {
        "nom": "Alice Exemple",
        "organisation": "Commune d’Exemple",
        "email": "alice@example.org",
        "sujet": "Un outil pour ma commune",
        "message": "Bonjour, pouvons-nous voir Budgetis ?",
        "consentement": "1",
        "site": "",
    }

    def test_valid_message_is_sent(self):
        response = self.post()
        self.assertRedirects(response, reverse("fr_contact") + "?envoye=1#formulaire", fetch_redirect_response=False)
        self.assertEqual(len(mail.outbox), 1)
        message = mail.outbox[0]
        self.assertEqual(message.to, ["contact@example.com"])
        self.assertEqual(message.reply_to, ["Alice Exemple <alice@example.org>"])
        self.assertIn("Budgetis", message.body)
        self.assertIn("Un outil pour ma commune", message.subject)

    def test_confirmation_is_shown(self):
        response = self.client.get(reverse("fr_contact") + "?envoye=1")
        self.assertContains(response, "votre message est parti")

    def test_honeypot_drops_message_silently(self):
        response = self.post(site="http://spam.example")
        self.assertEqual(response.status_code, 302)
        self.assertEqual(len(mail.outbox), 0)

    def test_errors_are_listed_and_values_kept(self):
        response = self.post(lang="en", email="nope", consentement="")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "could not be sent")
        self.assertContains(response, "doesn’t look valid")
        self.assertContains(response, "please tick the box")
        self.assertContains(response, 'value="Alice Exemple"')
        self.assertEqual(len(mail.outbox), 0)

    def test_unknown_subject_is_ignored(self):
        self.post(sujet="<script>")
        self.assertNotIn("<script>", mail.outbox[0].subject)


@override_settings(**TEST_SETTINGS)
class RobustnessTests(SimpleTestCase):
    def test_canonical_host_redirect(self):
        with self.settings(CANONICAL_HOST="beyondthewall.ch", ALLOWED_HOSTS=["beyondthewall.ch", "gregoryfavre.ch"]):
            response = self.client.get("/parcours/?x=1", HTTP_HOST="gregoryfavre.ch")
            self.assertEqual(response.status_code, 301)
            self.assertEqual(response["Location"], "https://beyondthewall.ch/parcours/?x=1")
            self.assertEqual(self.client.get("/", HTTP_HOST="beyondthewall.ch").status_code, 200)

    def test_mail_failure_shows_fallback(self):
        from unittest import mock
        with mock.patch("django.core.mail.EmailMessage.send", side_effect=OSError("smtp down")):
            response = self.client.post(reverse("fr_contact"), {**ContactFormTests.valid, "altcha": solved_altcha(self.client), "jeton": form_token(self.client)})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Écrivez-moi directement à contact@example.com")
        self.assertContains(response, 'value="Alice Exemple"')


@override_settings(**TEST_SETTINGS)
class AntiSpamTests(SimpleTestCase):
    def setUp(self):
        cache.clear()

    def data(self, **overrides):
        return {**ContactFormTests.valid, "altcha": solved_altcha(self.client), "jeton": form_token(self.client), **overrides}

    def test_challenge_endpoint(self):
        response = self.client.get(reverse("altcha_challenge"))
        self.assertEqual(response.status_code, 200)
        self.assertIn("signature", response.json())
        self.assertIn("no-cache", response["Cache-Control"])

    def test_widget_and_scripts_are_on_the_page(self):
        response = self.client.get(reverse("fr_contact"))
        self.assertContains(response, "<altcha-widget")
        self.assertContains(response, 'language="fr-fr"')
        self.assertContains(response, "js/altcha/altcha.min.js")
        self.assertContains(self.client.get(reverse("en_contact")), 'language="en"')

    def test_missing_altcha_is_refused_with_fallback(self):
        response = self.client.post(reverse("fr_contact"), self.data(altcha=""))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "vérification anti-robots")
        self.assertContains(response, "contact@example.com")
        self.assertEqual(len(mail.outbox), 0)

    def test_forged_altcha_is_refused(self):
        response = self.client.post(reverse("fr_contact"), self.data(altcha="eyJmb28iOiJiYXIifQ=="))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(mail.outbox), 0)

    def test_altcha_cannot_be_replayed(self):
        data = self.data()
        self.assertEqual(self.client.post(reverse("fr_contact"), data).status_code, 302)
        self.assertEqual(self.client.post(reverse("fr_contact"), data).status_code, 200)
        self.assertEqual(len(mail.outbox), 1)

    def test_too_fast_is_dropped_silently(self):
        with self.settings(CONTACT_MIN_SECONDS=60):
            response = self.client.post(reverse("fr_contact"), self.data())
        self.assertEqual(response.status_code, 302)
        self.assertEqual(len(mail.outbox), 0)

    def test_missing_token_is_dropped_silently(self):
        response = self.client.post(reverse("fr_contact"), self.data(jeton=""))
        self.assertEqual(response.status_code, 302)
        self.assertEqual(len(mail.outbox), 0)

    def test_rate_limit_per_address(self):
        with self.settings(CONTACT_RATE_LIMIT=2):
            for _ in range(2):
                self.assertEqual(self.client.post(reverse("fr_contact"), self.data(), REMOTE_ADDR="198.51.100.7").status_code, 302)
            response = self.client.post(reverse("fr_contact"), self.data(), REMOTE_ADDR="198.51.100.7")
            self.assertContains(response, "Trop de messages")
            other = self.client.post(reverse("fr_contact"), self.data(), REMOTE_ADDR="198.51.100.8")
            self.assertEqual(other.status_code, 302)
        self.assertEqual(len(mail.outbox), 3)
