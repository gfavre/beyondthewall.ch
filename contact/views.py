import logging

from django.conf import settings
from django.core.mail import EmailMessage
from django.shortcuts import redirect
from django.template.loader import render_to_string
from django.urls import reverse
from django.views.generic import FormView

from pages.views import page_context

from .forms import ContactForm

logger = logging.getLogger(__name__)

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
        return context

    def form_valid(self, form):
        if not form.is_spam:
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
