from django.shortcuts import render
from django.urls import reverse
from django.views.generic import TemplateView

# Titre et description de chaque page, par langue.
PAGES = {
    "home": {
        "fr": ("Gregory Favre — ingénieur, chef de projet, municipal à Genolier",
               "Je comprends vite des métiers très différents, puis je construis ce qui leur sert : projets sur mesure, outils pour les communes, conseil et gouvernance."),
        "en": ("Gregory Favre — engineer, project lead, municipal executive in Genolier",
               "I learn very different businesses fast, then build what they need: custom projects, tools for municipalities, boards and governance."),
    },
    "collectivites": {
        "fr": ("Outils numériques pour les communes — Beyond the Wall",
               "Kepchup, Budgetis, grandesalle et sites communaux : des outils pensés de l’intérieur par un municipal des finances."),
        "en": ("Digital tools for municipalities — Beyond the Wall",
               "Kepchup, Budgetis, grandesalle and municipal websites: tools designed from the inside by a municipal finance executive."),
    },
    "projets": {
        "fr": ("Projets sur mesure — Beyond the Wall",
               "Banque, paie, commerce international, logistique, sécurité, horlogerie : des métiers très différents, une même façon de faire."),
        "en": ("Custom projects — Beyond the Wall",
               "Banking, payroll, international trade, logistics, security, watchmaking: very different businesses, the same way of working."),
    },
    "parcours": {
        "fr": ("Parcours et gouvernance — Gregory Favre",
               "Un regard d’ingénieur au-delà de la technique : vingt ans de projets techniques, mandats publics, conseil d’administration."),
        "en": ("Experience and governance — Gregory Favre",
               "An engineer’s eye, beyond the technology: twenty years of technical projects, public office, a board seat."),
    },
    "contact": {
        "fr": ("Contact — Beyond the Wall",
               "Un projet, un outil pour votre commune, un regard extérieur pour votre conseil : écrivez-moi ou appelez-moi."),
        "en": ("Contact — Beyond the Wall",
               "A project, a tool for your municipality, an outside view for your board: write or call."),
    },
}


def page_context(request, page, lang):
    title, description = PAGES[page][lang]
    return {
        "page": page,
        "lang": lang,
        "page_title": title,
        "page_description": description,
        "url_fr": request.build_absolute_uri(reverse(f"fr_{page}")),
        "url_en": request.build_absolute_uri(reverse(f"en_{page}")),
    }


class PageView(TemplateView):
    page = None
    lang = "fr"

    def get_template_names(self):
        return [f"pages/{self.lang}/{self.page}.html"]

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(page_context(self.request, self.page, self.lang))
        return context


class TextView(TemplateView):
    content_type = "text/plain; charset=utf-8"


class VCardView(TemplateView):
    template_name = "vcard.vcf"
    content_type = "text/vcard; charset=utf-8"

    def render_to_response(self, context, **kwargs):
        response = super().render_to_response(context, **kwargs)
        response["Content-Disposition"] = 'attachment; filename="Gregory-Favre.vcf"'
        return response


def page_not_found(request, exception=None):
    lang = "en" if request.path.startswith("/en/") else "fr"
    title = "Page introuvable — Beyond the Wall" if lang == "fr" else "Page not found — Beyond the Wall"
    return render(request, "404.html", {"lang": lang, "page_title": title, "page": "404"}, status=404)


class SitemapView(TemplateView):
    template_name = "sitemap.xml"
    content_type = "application/xml; charset=utf-8"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        build = self.request.build_absolute_uri
        context["pairs"] = [(build(reverse(f"fr_{p}")), build(reverse(f"en_{p}"))) for p in PAGES]
        return context
