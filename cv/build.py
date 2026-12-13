"""Génère les CV PDF (FR et EN) de static/docs à partir de cv/fr.html et cv/en.html.

    pip install weasyprint
    CONTACT_EMAIL=… python cv/build.py

En français, les espaces avant : ; ! ? » et après « deviennent des espaces fines
insécables (typographie romande) au moment de la génération.
"""
import os
import re
import sys
from pathlib import Path

from weasyprint import HTML

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "static" / "docs"
TARGETS = {"fr": "Gregory_Favre_CV.pdf", "en": "Gregory_Favre_Resume.pdf"}
NNBSP = " "


def romand(html):
    def fix(text):
        text = re.sub(r"[  ]+([:;!?»])", NNBSP + r"\1", text)
        return re.sub(r"«[  ]+", "«" + NNBSP, text)

    # Ne touche qu'au texte, jamais aux balises ni aux attributs.
    return re.sub(r">([^<]+)<", lambda m: ">" + fix(m.group(1)) + "<", html)


def main():
    email = os.environ.get("CONTACT_EMAIL")
    if not email:
        sys.exit("CONTACT_EMAIL manquant")
    for lang, name in TARGETS.items():
        src = (HERE / f"{lang}.html").read_text(encoding="utf-8").replace("{{EMAIL}}", email)
        if lang == "fr":
            src = romand(src)
        HTML(string=src, base_url=str(HERE) + "/").write_pdf(OUT / name)
        print(OUT / name)


if __name__ == "__main__":
    main()
