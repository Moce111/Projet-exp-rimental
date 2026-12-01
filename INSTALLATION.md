# Installation et lancement

Le rapport du projet est dans le [README](./README.md).

La version web est un site statique dans [web](./web). Elle peut être hébergée
par GitHub Pages. Les réponses sont ajoutées à un Google Sheet par
[Google Apps Script](./google-apps-script/Code.gs).

## Configurer Google Sheets

1. Créez un Google Sheet dans le Drive qui recevra les résultats.
2. Dans **Extensions > Apps Script**, copiez le contenu de
   `google-apps-script/Code.gs`.
3. Enregistrez, puis choisissez **Déployer > Nouveau déploiement**.
4. Choisissez **Application web**, exécutez l'application en tant que vous-même
   et autorisez l'accès à **Toute personne**.
5. Copiez l'URL `/exec` du déploiement dans
   `web/config.js`, à la place de la chaîne vide :

   ```js
   window.GOOGLE_SHEETS_ENDPOINT = "https://script.google.com/macros/s/ID/exec";
   ```

Ne mettez jamais de clé privée ou de mot de passe dans le dépôt GitHub. L'URL
du déploiement est publique ; ne placez donc pas d'informations confidentielles
dans les réponses et envisagez une protection supplémentaire si nécessaire.

## Publier sur GitHub Pages

1. Poussez le contenu du projet sur un dépôt GitHub.
2. Dans **Settings > Pages**, choisissez **GitHub Actions** comme source.
3. Poussez sur la branche `main`. Le workflow `.github/workflows/pages.yml`
   construit le site avec Jekyll : le `README.md` devient la page d'accueil
   (le rapport) et l'expérience est publiée dans le sous-dossier `web/`.

L'URL du rapport sera `https://UTILISATEUR.github.io/NOM-DU-DEPOT/` et celle de
l'expérience `https://UTILISATEUR.github.io/NOM-DU-DEPOT/web/`.
Le site utilise des chemins relatifs afin de fonctionner avec cette URL de
projet.

## Lancer l'expérience sur n'importe quel ordinateur

Il suffit d'un navigateur récent (Chrome, Firefox, Edge, Safari) et de Python
(ou de n'importe quel petit serveur HTTP) :

```powershell
python -m http.server 8000 --directory .\web
```

Puis ouvrez <http://localhost:8000>.

Si `window.GOOGLE_SHEETS_ENDPOINT` est vide dans `web/config.js`, l'expérience
fonctionne en **mode local** : rien n'est envoyé sur Internet et un bouton
« Télécharger mes réponses (CSV) » apparaît à la fin. Le fichier a les mêmes
colonnes que l'export du Google Sheet ; il peut être passé tel quel à
`analysis/anonymiser.py`.

Une version de bureau en Go (goxpyriment) est aussi présente (`main.go`) ; elle
n'a pas servi à la collecte des données.

## Refaire l'analyse

```bash
pip install -r analysis/requirements.txt
python analysis/anonymiser.py "export_brut.csv"   # seulement à partir de l'export brut (ne pas le publier)
python analysis/analyse.py
```

Les réponses peuvent contenir des données d'étude : ajoutez l'information et
le consentement requis par votre protocole avant une collecte réelle.
