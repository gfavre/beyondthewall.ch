# beyondthewall.ch

Site de Beyond the Wall Sàrl (Gregory Favre), en français et en anglais.

Django 5.2 (LTS, support jusqu'en avril 2028), sans base de données : les pages
sont des gabarits, le formulaire de contact envoie un e-mail. Les fichiers
statiques (polices, images, CV) sont servis par WhiteNoise ; aucune ressource
n'est chargée chez un tiers.

## Développement

    python3 -m venv .venv && source .venv/bin/activate
    pip install -r requirements.txt
    DJANGO_DEBUG=1 python manage.py runserver

En mode DEBUG, les e-mails du formulaire s'affichent dans la console.

Tests :

    DJANGO_DEBUG=1 python manage.py test tests

## Organisation

- `pages/templates/pages/fr/` et `pages/templates/pages/en/` : une page par fichier
  (accueil, collectivités, projets, parcours, contact). Le texte se modifie là.
- `pages/views.py` : titres et descriptions des pages (référencement).
- `contact/` : formulaire (champ piège anti-robots, pas de captcha externe).
- `static/` : feuille de style, polices hébergées, images, CV en PDF.
- `templates/` : gabarit commun, 404, robots.txt, sitemap.xml, vCard.

Adresses : `/`, `/collectivites/`, `/projets/`, `/parcours/`, `/contact/` et
`/en/`, `/en/municipalities/`, `/en/projects/`, `/en/experience/`, `/en/contact/`.

## Production (serveur actuel, supervisor + gunicorn)

Première installation, sur le serveur :

    cd ~/apps && git clone git@github.com:gfavre/beyondthewall.ch.git beyondthewall
    cd beyondthewall && git checkout refonte-2026     # puis master une fois fusionnée
    python3.11 -m venv ~/.virtualenvs/beyondthewall   # Python 3.10 ou plus récent
    ~/.virtualenvs/beyondthewall/bin/pip install -r requirements.txt
    cp .env.example .env && chmod 600 .env            # remplir les valeurs
    cp deploy/supervisor-beyondthewall.conf ~/supervisor/beyondthewall.conf
    ./deploy/update.sh

Mises à jour suivantes : `./deploy/update.sh` (git pull, dépendances,
vérifications, fichiers statiques, redémarrage).

Clé secrète : `python -c "import secrets; print(secrets.token_urlsafe(50))"`.

E-mails : Postmark en SMTP (`smtp.postmarkapp.com`, port 587). L'expéditeur
doit être vérifié chez Postmark (domaine beyondthewall.ch avec DKIM et
Return-Path, ou signature d'expéditeur).

Avec Docker, si un jour l'hébergement change :

    docker build -t beyondthewall .
    docker run --env-file .env -p 8000:8000 beyondthewall
