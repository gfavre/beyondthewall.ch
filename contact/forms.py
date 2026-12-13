from django import forms

SUBJECTS = {
    "fr": ["Un projet sur mesure", "Un outil pour ma commune", "Organisation et gouvernance", "Autre chose"],
    "en": ["A custom project", "A tool for my municipality", "Organization and governance", "Something else"],
}

LABELS = {
    "fr": {"nom": "Nom", "organisation": "Organisation", "email": "E-mail", "telephone": "Téléphone",
           "sujet": "Sujet", "message": "Message", "consentement": "Protection des données"},
    "en": {"nom": "Name", "organisation": "Organization", "email": "Email", "telephone": "Phone",
           "sujet": "Topic", "message": "Message", "consentement": "Privacy"},
}

ERRORS = {
    "fr": {"required": "ce champ est obligatoire.", "invalid": "cette adresse ne semble pas valide.",
           "consent": "merci de cocher la case."},
    "en": {"required": "this field is required.", "invalid": "this address doesn’t look valid.",
           "consent": "please tick the box."},
}


class ContactForm(forms.Form):
    nom = forms.CharField(max_length=120)
    organisation = forms.CharField(max_length=160, required=False)
    email = forms.EmailField(max_length=200)
    telephone = forms.CharField(max_length=40, required=False)
    sujet = forms.CharField(max_length=80, required=False)
    message = forms.CharField(max_length=5000)
    consentement = forms.BooleanField()
    # Champ piège invisible : un humain le laisse vide, un robot le remplit.
    site = forms.CharField(required=False)

    def __init__(self, *args, lang="fr", **kwargs):
        super().__init__(*args, **kwargs)
        self.lang = lang
        for name, field in self.fields.items():
            field.label = LABELS[lang].get(name, name)
            field.error_messages["required"] = ERRORS[lang]["required"]
            field.error_messages["invalid"] = ERRORS[lang]["invalid"]
        self.fields["consentement"].error_messages["required"] = ERRORS[lang]["consent"]

    def clean_sujet(self):
        sujet = self.cleaned_data.get("sujet", "")
        return sujet if sujet in SUBJECTS[self.lang] else ""

    @property
    def is_spam(self):
        return bool(self.data.get("site"))
