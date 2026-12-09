import logging

from django.conf import settings
from django.core.mail import EmailMessage
from django.http import JsonResponse
from django.shortcuts import redirect
from django.template.loader import render_to_string
from django.urls import reverse
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET
from django.views.generic import FormView

from pages.views import page_context

from . import antispam
from .forms import ContactForm

logger = logging.getLogger(__name__)

CHECK_FAILED = {
    "fr": "La vérification anti-robots n’a pas abouti. Elle a besoin de JavaScript"
          "\u202f; réessayez, ou écrivez-moi directement à {email}.",
    "en": "The anti-robot check didn’t complete. It needs JavaScript; try again, "
          "or write to me directly at {email}.",
}
RATE_LIMITED = {
    "fr": "Trop de messages envoyés depuis votre connexion. Réessayez dans une heure, "
          "ou écrivez-moi directement à {email}.",
    "en": "Too many messages sent from your connection. Try again in an hour, "
          "or write to me directly at {email}.",
}

SEND_FAILED = {
    "fr": "Le serveur d’envoi ne répond pas. Écrivez-moi directement à {email}.",
    "en": "The mail server isn’t responding. Please write to me directly at {email}.",
}


class ContactView(FormView):
    form_class = ContactForm
    lang = "fr"

    def get_template_names(self):
        return [f"pages/{self.lang}/contact.html"]

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["lang"] = self.lang
        return kwargs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(page_context(self.request, "contact", self.lang))
        context["sent"] = self.request.GET.get("envoye") == "1"
        context["form_token"] = antispam.form_token()
        return context

    def form_valid(self, form):
        email = settings.CONTACT_EMAIL
        # Robots évidents (champ piège rempli, envoi instantané) : on fait comme si
        # tout s'était bien passé, sans rien leur apprendre.
        silent_drop = form.is_spam or antispam.submitted_too_fast(self.request.POST.get("jeton", ""))
        if not silent_drop:
            if not antispam.verify_altcha(self.request.POST.get("altcha", "")):
                form.add_error(None, CHECK_FAILED[self.lang].format(email=email))
                return self.form_invalid(form)
            if antispam.rate_limited(self.request):
                form.add_error(None, RATE_LIMITED[self.lang].format(email=email))
                return self.form_invalid(form)
        if not silent_drop:
            data = form.cleaned_data
            body = render_to_string("contact/email.txt", {"data": data, "lang": self.lang})
            subject = f"[beyondthewall.ch] {data['sujet'] or 'Message'} — {data['nom']}"
            message = EmailMessage(
                subject=subject,
                body=body,
                from_email=settings.DEFAULT_FROM_EMAIL,
                to=settings.CONTACT_RECIPIENTS,
                reply_to=[f"{data['nom']} <{data['email']}>"],
            )
            try:
                message.send(fail_silently=False)
            except Exception:
                logger.exception("Échec de l'envoi du message de contact")
                form.add_error(None, SEND_FAILED[self.lang].format(email=settings.CONTACT_EMAIL))
                return self.form_invalid(form)
            logger.info("Message de contact envoyé (%s)", self.lang)
        return redirect(reverse(f"{self.lang}_contact") + "?envoye=1#formulaire")


@never_cache
@require_GET
def challenge(request):
    """Énigme ALTCHA demandée par le navigateur à l'affichage du formulaire."""
    return JsonResponse(antispam.new_challenge())
