# Site de Pompio

Site statique de Pompio, publié par GitHub Pages :
https://moncocondouillet.github.io/pompio-site/

- `index.html` : présentation de l’application.
- `partenariats.html` + `partenariats.js` : page Partenariats (catégories, charte d’indépendance, formulaire qui prépare un e-mail ;
  aucun envoi, aucun service externe). Sa charte et son information RGPD reprennent mot pour mot
  `LegalTexts` de l’application (vérifié par `test/release/contact_and_legal_sync_test.dart`).
- `conseils.html`, `conseils-electrique.html`, `conseils/` : les conseils de l’application, publiés chaque lundi.
  **Pages générées, ne pas les modifier à la main** : voir « Conseils » plus bas.
- `confidentialite.html` : notice de confidentialité (URL déclarée dans la Play Console).
- `mentions-legales.html` : éditeur, hébergeur, indépendance.
- `style.css` : styles de toutes les pages (mode clair et sombre).
- `script.js` : animations légères (apparitions, compteur de prix, en-tête),
  désactivées si le système demande de réduire les animations.
- `fonts/` : Geist et Geist Mono (SIL Open Font License, voir `fonts/OFL.txt`),
  hébergées ici pour ne charger aucune ressource externe.
- `sitemap.xml` : à déclarer dans Google Search Console.

Aucun cookie, aucune police ni ressource externe, aucun outil de mesure d’audience.

## Conseils

`tools/build_conseils.py` génère les pages des conseils, le bloc « Conseils » de l’accueil
(entre `<!-- conseils:debut -->` et `<!-- conseils:fin -->` dans `index.html`) et `sitemap.xml`.

- Le calendrier suit `publishAt`. Seul le premier conseil thermique est avancé au 18 décembre 2026 sur le site, via `DATES_WEB`. Sa mise en page est dans `tools/premier_plein.html` et `magazine.css`. Les crédits et la licence des trois photographies figurent dans l’article.
- « À la une » : le dernier conseil qui porte un rappel avant départ dans l’application,
  sinon le dernier conseil paru.
- Illustration : la photo de l’article quand il en a une, sinon son dessin (`img/conseils/`).
- `data/` contient la copie des deux fichiers d’articles de l’application
  (`assets/editorial/pompio_articles_2026_2027.json` et `…_ev_2026_2027.json`) :
  les recopier ici quand ils changent. Ce dépôt étant public, les articles à venir
  y sont lisibles dans ces fichiers, même s’ils ne sont pas encore sur le site.
- `.github/workflows/conseils.yml` lance le script chaque lundi peu après minuit
  (heure de Paris) et enregistre le résultat. Pour le lancer à la main :
  `python3 tools/build_conseils.py`, ou `--today 2027-02-16` pour prévisualiser une date.

Pour changer l’en-tête, le pied de page ou une page de conseils, modifier `index.html`
ou le script, puis relancer le script : les pages générées reprennent l’en-tête et le
pied de page de `index.html`.

La notice de confidentialité est la copie de `docs/legal/confidentialite.html` du
dépôt de l’application (privé), qui fait foi et dont les tests vérifient le
contenu. Recopiez-la ici à chaque changement, avec la même date.

Le code de l’application n’est pas dans ce dépôt.

Ne pas renommer ce dépôt : son nom fait partie de l’adresse GitHub Pages, donc
de l’URL de la notice de confidentialité déclarée dans la Play Console.
