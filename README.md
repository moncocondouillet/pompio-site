# Site de Pompio

Site statique de Pompio, publié par GitHub Pages :
https://moncocondouillet.github.io/pompio-site/

- `index.html` : présentation de l’application.
- `partenariats.html` + `partenariats.js` : page Partenariats (catégories, charte d’indépendance, formulaire qui prépare un e-mail ;
  aucun envoi, aucun service externe). Sa charte et son information RGPD reprennent mot pour mot
  `LegalTexts` de l’application (vérifié par `test/release/contact_and_legal_sync_test.dart`).
- `confidentialite.html` : notice de confidentialité (URL déclarée dans la Play Console).
- `mentions-legales.html` : éditeur, hébergeur, indépendance.
- `style.css` : styles de toutes les pages (mode clair et sombre).
- `script.js` : animations légères (apparitions, compteur de prix, en-tête),
  désactivées si le système demande de réduire les animations.
- `fonts/` : Geist et Geist Mono (SIL Open Font License, voir `fonts/OFL.txt`),
  hébergées ici pour ne charger aucune ressource externe.
- `sitemap.xml` : à déclarer dans Google Search Console.

Aucun cookie, aucune police ni ressource externe, aucun outil de mesure d’audience.

La notice de confidentialité est la copie de `docs/legal/confidentialite.html` du
dépôt de l’application (privé), qui fait foi et dont les tests vérifient le
contenu. Recopiez-la ici à chaque changement, avec la même date.

Le code de l’application n’est pas dans ce dépôt.

Ne pas renommer ce dépôt : son nom fait partie de l’adresse GitHub Pages, donc
de l’URL de la notice de confidentialité déclarée dans la Play Console.
