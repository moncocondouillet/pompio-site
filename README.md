# Site de Bonarrêt

Site statique de Bonarrêt, publié par GitHub Pages :
https://moncocondouillet.github.io/pompio-site/

- `index.html` : présentation de l’application.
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

## Nom et adresse

Le service s’appelle désormais **Bonarrêt** (anciennement Pompio, nom déjà pris).
Le dépôt garde son nom `pompio-site` : le renommer changerait l’adresse
GitHub Pages, et donc l’URL de la notice de confidentialité déclarée dans la
Play Console. L’adresse définitive sera `bonarret.fr` : une fois le domaine
acheté, ajouter un fichier `CNAME` contenant `bonarret.fr`, configurer le DNS
chez le registraire, puis remplacer l’ancienne adresse dans `index.html`
(canonical, Open Graph, JSON-LD) et `sitemap.xml`.
