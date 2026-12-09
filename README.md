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

Installation sur le serveur (Python 3.11 sans ensurepip : pip s'installe à part) :

    cd ~/apps && git clone -b refonte-2026 git@github.com:gfavre/beyondthewall.ch.git beyondthewall-2026
    cd beyondthewall-2026
    python3.11 -m venv --without-pip ~/.virtualenvs/beyondthewall-2026
    curl -sS https://bootstrap.pypa.io/get-pip.py | ~/.virtualenvs/beyondthewall-2026/bin/python
    ~/.virtualenvs/beyondthewall-2026/bin/pip install -r requirements.txt
    cp .env.example .env && chmod 600 .env            # remplir les valeurs
    cp deploy/supervisor-beyondthewall.conf ~/supervisor/beyondthewall.conf
    supervisorctl reread && supervisorctl update

Les valeurs du `.env` qui contiennent des caractères spéciaux se mettent entre
apostrophes. Ne pas activer d'ancien virtualenv dans la session : ses variables
(DJANGO_SETTINGS_MODULE…) gêneraient les commandes manuelles.

Mises à jour suivantes : `./deploy/update.sh` (git pull, dépendances,
vérifications, fichiers statiques, redémarrage).

Clé secrète : `python -c "import secrets; print(secrets.token_urlsafe(50))"`.

E-mails : Postmark en SMTP (`smtp.postmarkapp.com`, port 587). L'expéditeur
doit être vérifié chez Postmark (domaine beyondthewall.ch avec DKIM et
Return-Path, ou signature d'expéditeur).

Avec Docker, si un jour l'hébergement change :

    docker build -t beyondthewall .
    docker run --env-file .env -p 8000:8000 beyondthewall
