#!/usr/bin/env python3
"""Génère les pages « Conseils » du site à partir des articles de l'application.

    python3 tools/build_conseils.py                  # date du jour, heure de Paris
    python3 tools/build_conseils.py --today 2027-02-16   # pour prévisualiser

Règles :
- un article apparaît à sa date de publication web,
  jamais avant ;
- « à la une » : le dernier conseil qui porte un rappel avant départ (les
  conseils mensuels notifiés dans l'application), sinon le dernier conseil paru ;
- la photo de l'article quand il en a une, sinon son dessin.

Le script n'utilise que la bibliothèque standard. Il réécrit :
conseils.html, conseils-electrique.html, conseils/**/*.html, le bloc
« Conseils » de index.html (entre les deux repères) et sitemap.xml.
Les données viennent de data/ : copies des deux fichiers d'articles de
l'application, à recopier ici quand ils changent.
"""
from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://moncocondouillet.github.io/pompio-site/"
NB = "\u00a0"
JOURS = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]
MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août",
        "septembre", "octobre", "novembre", "décembre"]
# Pages fixes du plan du site : date de leur dernière modification.
PAGES_FIXES = {"": "2026-12-25", "partenariats.html": "2026-12-25"}
# Le premier conseil a été avancé sur le site uniquement.
PREMIER_PLEIN = "bien-demarrer-avec-pompio-le-plein-au-bon-endroit"
DATES_WEB = {PREMIER_PLEIN: "2026-12-18"}
MISES_A_JOUR = {PREMIER_PLEIN: "2026-12-19"}

# Cette capture ne peut être affichée qu’une fois le conseil paru.
CAPTURE_SLUG = "route-des-vacances-dhiver-quand-faut-il-faire-le-plein"

FLECHE = ('<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
          'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>')


def typo(text: str) -> str:
    """Espaces insécables de la typographie française."""
    text = re.sub(r" ([?!:;»])", NB + r"\1", text)
    text = text.replace("« ", "«" + NB)
    text = re.sub(r"(\d) (km|kW|kWh|cts|€|min|h|L|%)(?![\w])", r"\1" + NB + r"\2", text)
    return text


def esc(text: str) -> str:
    return html.escape(typo(text), quote=True)


def date_fr(d: dt.date, jour: bool = False, annee: bool = True) -> str:
    n = "1er" if d.day == 1 else str(d.day)
    s = f"{n} {MOIS[d.month - 1]}" + (f" {d.year}" if annee else "")
    return f"{JOURS[d.weekday()]} {s}" if jour else s


class Rubrique:
    """Une famille de conseils : thermique ou électrique."""

    def __init__(self, cle: str, fichier: str, page: str, dossier: str, dessins: str, nom: str):
        self.cle, self.page, self.dossier, self.dessins, self.nom = cle, page, dossier, dessins, nom
        data = json.loads((ROOT / "data" / fichier).read_text(encoding="utf-8"))
        vis = data.get("visualSystem", {})
        self.svg = {k: v.get("file") for k, v in vis.get("level1", {}).get("catalog", {}).items()}
        self.photo = {k: Path(v.get("file", "")).name for k, v in vis.get("level2", {}).get("catalog", {}).items()}
        self.articles = []
        for a in data.get("articles", []):
            try:
                a["publishAt"] = DATES_WEB.get(a["slug"], a["publishAt"])
                if a["slug"] == PREMIER_PLEIN:
                    a["readTimeMinutes"] = 2  # version enrichie sur le web
                a["_date"] = dt.date.fromisoformat(a["publishAt"])
                a["_rub"] = self
                if a.get("slug") and a.get("title") and a.get("sections"):
                    self.articles.append(a)
            except (KeyError, ValueError):
                continue  # une entrée invalide est ignorée, jamais toute la liste
        self.articles.sort(key=lambda a: a["_date"])

    def parus(self, today: dt.date) -> list[dict]:
        return [a for a in self.articles if a["_date"] <= today]

    def image(self, a: dict) -> str:
        """Chemin de l'illustration, depuis la racine du site."""
        if a["slug"] == PREMIER_PLEIN:
            return "img/conseils/photo/arrivee-station.webp"
        v = a.get("visual") or {}
        p = self.photo.get(v.get("photoMaster") or "")
        if p and (ROOT / "img/conseils/photo" / p).exists():
            return f"img/conseils/photo/{p}"
        s = self.svg.get(v.get("masterSvg") or "")
        if s and (ROOT / self.dessins / Path(s).name).exists():
            return f"{self.dessins}/{Path(s).name}"
        return "img/conseils/photo/road-general.webp"

    def url(self, a: dict) -> str:
        return f"{self.dossier}/{a['slug']}.html"


def a_la_une(parus: list[dict]) -> dict | None:
    notifies = [a for a in parus if (a.get("localNotification") or {}).get("enabled")]
    return (notifies or parus or [None])[-1]


# ── Gabarit commun : en-tête et pied de page repris de index.html ─────────────

def gabarit() -> tuple[str, str]:
    idx = (ROOT / "index.html").read_text(encoding="utf-8")
    entete = idx[idx.index('  <header class="top">'):idx.index('  <main id="contenu">')]
    pied = idx[idx.index("  <footer>"):idx.index("</body>")]
    for a, b in [('href="#fonctionnement"', 'href="./#fonctionnement"'), ('href="#classement"', 'href="./#classement"'),
                 ('href="#confidentialite"', 'href="./#confidentialite"'), ('href="#partenariats"', 'href="./#partenariats"')]:
        entete = entete.replace(a, b)
    entete = entete.replace('<a href="conseils.html">Conseils</a>', '<a href="conseils.html" aria-current="page">Conseils</a>')
    return entete, pied


def prefixer(fragment: str, prefixe: str) -> str:
    """Adapte les liens relatifs d'un fragment écrit pour la racine du site."""
    if not prefixe:
        return fragment

    def sub(m: re.Match) -> str:
        attr, url = m.group(1), m.group(2)
        if re.match(r"(https?:|mailto:|#|data:)", url):
            return m.group(0)
        if url.startswith("./"):
            url = url[2:]
        return f'{attr}="{prefixe}{url}"'

    return re.sub(r'\b(href|src)="([^"]*)"', sub, fragment)


def page(titre: str, description: str, chemin: str, corps: str, prefixe: str, extra_head: str = "",
         og_image: str = "img/banniere.png", *, kind: str = "website", indexable: bool = True) -> str:
    entete, pied = gabarit()
    robots = "index, follow, max-image-preview:large" if indexable else "noindex, follow"
    return f"""<!doctype html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(titre)}</title>
  <meta name="description" content="{esc(description)}">
  <link rel="canonical" href="{BASE}{chemin}">
  <meta name="robots" content="{robots}">
  <meta name="theme-color" content="#0E211B">
  <script>document.documentElement.classList.add("js");</script>

  <link rel="icon" type="image/png" href="{prefixe}img/favicon.png">
  <link rel="apple-touch-icon" href="{prefixe}img/icone-192.png">
  <link rel="stylesheet" href="{prefixe}style.css?v=20261219">
  <meta property="og:type" content="{kind}">
  <meta property="og:locale" content="fr_FR">
  <meta property="og:site_name" content="Et Clac">
  <meta property="og:title" content="{esc(titre)}">
  <meta property="og:description" content="{esc(description)}">
  <meta property="og:image" content="{BASE}{og_image}">
  <meta property="og:url" content="{BASE}{chemin}">
  <meta name="twitter:card" content="summary_large_image">
{extra_head}  <script src="{prefixe}script.js" defer></script>
</head>
<body>
  <a class="skip" href="#contenu">Aller au contenu</a>

{prefixer(entete, prefixe)}{corps}
{prefixer(pied, prefixe)}</body>
</html>
"""


# ── Morceaux de page ──────────────────────────────────────────────────────────

def meta_ligne(a: dict, annee: bool = False, duree: bool = True) -> str:
    m = f"{esc(a.get('category', 'Conseil'))} · {date_fr(a['_date'], annee=annee)}"
    return m + (f" · {a.get('readTimeMinutes', 3)}{NB}min" if duree else "")


def bloc_une(a: dict, rub: Rubrique, drapeau: str, eager: bool = False) -> str:
    charge = "" if eager else ' loading="lazy"'
    return f"""<a class="tip-une reveal" href="{rub.url(a)}">
          <span class="ph"><img src="{rub.image(a)}" width="960" height="540"{charge} decoding="async" alt=""><span class="flag">{drapeau}</span></span>
          <span class="tip-meta">{meta_ligne(a, annee=True)}</span>
          <h3>{esc(a['title'])}</h3>
          <span class="lede">{esc(a.get('lead', ''))}</span>
          <span class="more">Lire le conseil
            {FLECHE}
          </span>
        </a>"""


def ligne(a: dict, rub: Rubrique) -> str:
    return (f'<li><a href="{rub.url(a)}"><img src="{rub.image(a)}" width="960" height="540" loading="lazy" decoding="async" alt="">'
            f'<span><span class="tip-meta">{meta_ligne(a, duree=False)}</span><b>{esc(a["title"])}</b></span></a></li>')


def carte(a: dict, rub: Rubrique, une: dict | None) -> str:
    drapeau = '<span class="flag">À la une</span>' if une is a else ""
    return (f'          <li class="reveal"><a class="tip-card" href="{rub.url(a)}"><span class="ph"><img src="{rub.image(a)}" width="960" height="540" '
            f'loading="lazy" decoding="async" alt="">{drapeau}</span><span class="tip-meta">{meta_ligne(a)}</span><b>{esc(a["title"])}</b></a></li>')


def bientot(rub: Rubrique, lien: bool = False) -> str:
    premier = rub.articles[0]["_date"] if rub.articles else None
    quand = f"le {date_fr(premier, jour=True)}" if premier else "bientôt"
    suite = f'''
            <a class="more" href="conseils.html">La page Conseils
              {FLECHE}
            </a>''' if lien else ""
    return f"""<div class="tip-soon reveal">
          <span class="ph"><img src="img/conseils/photo/road-general.webp" width="960" height="540" loading="lazy" decoding="async" alt=""></span>
          <div>
            <p class="tip-head">Rendez-vous lundi</p>
            <h3>Premier conseil {quand}.</h3>
            <p>Puis un nouveau conseil chaque lundi : comprendre les prix, préparer un départ, recharger au bon moment. Les mêmes conseils que dans l’application, lisibles ici.</p>{suite}
          </div>
        </div>"""


def bloc_accueil(rub: Rubrique, today: dt.date) -> str:
    """Le bloc « Conseils » de la page d'accueil."""
    parus = rub.parus(today)
    if not parus:
        return f"""<div class="tips solo">
          {typo(bientot(rub, lien=True))}
        </div>"""
    une = a_la_une(parus)
    drapeau = "À la une · avant le départ" if (une.get("localNotification") or {}).get("enabled") else "Le conseil de la semaine"
    autres = [a for a in reversed(parus) if a is not une][:3]
    liste = ""
    if autres:
        liste = f"""
          <div class="reveal" style="--d:1">
            <p class="tip-head">Les derniers conseils du lundi</p>
            <ul class="tip-list">
              {(chr(10) + '              ').join(ligne(a, rub) for a in autres)}
            </ul>
            <a class="more" href="conseils.html">Tous les conseils, thermique et électrique
              {FLECHE}
            </a>
          </div>"""
    return f"""<div class="tips{'' if autres else ' solo'}">
          {bloc_une(une, rub, drapeau)}{liste}
        </div>"""


def page_archive(rub: Rubrique, autre: Rubrique, today: dt.date) -> str:
    parus = rub.parus(today)
    une = a_la_une(parus)
    onglets = (f'<p class="tabs"><a href="{rub.page}" aria-current="true">{rub.nom}</a>'
               f'<a href="{autre.page}">{autre.nom}</a></p>')
    if not parus:
        haut = f"""<div class="tips solo">
        {bientot(rub)}
      </div>"""
        mois_html = ""
    else:
        notifie = (une.get("localNotification") or {}).get("enabled")
        dernier = parus[-1]
        bref = "".join(f"<li>{esc(s)}</li>" for s in une.get("summary", []))
        cote = ""
        if dernier is not une:
            cote += f"""<p class="tip-head">Le conseil de la semaine</p>
          <ul class="tip-list">
            {ligne(dernier, rub)}
          </ul>
          """
        if bref:
            marge = ' style="margin-top:40px"' if cote else ""
            cote += f"""<p class="tip-head"{marge}>À retenir, à la une</p>
          <ul class="brief">{bref}</ul>"""
        haut = f"""<div class="tips">
        {bloc_une(une, rub, "À la une · avant le départ" if notifie else "Le conseil de la semaine", eager=True)}
        <div class="reveal" style="--d:1">
          {cote}
        </div>
      </div>"""
        groupes: dict[tuple[int, int], list[dict]] = {}
        for a in reversed(parus) if len(parus) > 1 else []:
            groupes.setdefault((a["_date"].year, a["_date"].month), []).append(a)
        mois_html = ""
        for (an, mo), arts in groupes.items():
            ident = f"m-{an}-{mo:02d}"
            mois_html += f"""
      <section class="month" aria-labelledby="{ident}">
        <h2 id="{ident}">{MOIS[mo - 1].capitalize()} {an}</h2>
        <ul class="tip-grid">
{chr(10).join(carte(a, rub, une) for a in arts)}
        </ul>
      </section>"""
    capture = any(a["slug"] == CAPTURE_SLUG for r in (rub, autre) for a in r.parus(today))
    scene = ('<div class="stage reveal">\n          <div class="device"><img src="img/article.webp" width="540" height="1170" loading="lazy" decoding="async" '
             'alt="Un conseil dans l’application : « En bref », puis les stations autour de vous."></div>\n        </div>\n        ') if capture else ""
    corps = f"""  <main id="contenu" class="tips-page">
    <div class="wrap tips-top">
      <p class="meta">Et Clac · conseils</p>
      <h1>Un conseil<br>chaque lundi.</h1>
      <p class="lead-doc">Carburant ou recharge : chaque semaine, un conseil clair pour dépenser moins et rouler l’esprit tranquille. Avant chaque grand départ, le conseil du moment passe à la une.</p>
      {onglets}

      {haut}
{mois_html}

      <section class="feat tips-app{'' if capture else ' solo'}" aria-labelledby="app-titre">
        {scene}<div class="reveal" style="--d:1">
          <p class="eyebrow">Dans l’application</p>
          <h2 id="app-titre">Des conseils adaptés à ce qui vous entoure.</h2>
          <p>Dans l’application, chaque article s’accompagne directement de vos options de plein ou de recharge : stations proches, prix et distances calculés sur votre téléphone. Les rappels avant les grands départs ne sont envoyés que si vous les activez.</p>
          <p class="soon-ink">Bientôt sur Google Play · Android 7 et plus</p>
        </div>
      </section>
    </div>
  </main>
"""
    sujet = "carburant" if rub.cle == "thermique" else "recharge électrique"
    titre = (f"Conseils {sujet} : payer moins et mieux rouler, chaque lundi | Et Clac")
    desc = ("Chaque lundi, un conseil pratique pour dépenser moins en carburant : prix, plein, départs en vacances, consommation."
            if rub.cle == "thermique" else
            "Chaque lundi, un conseil pratique pour la voiture électrique : recharge, bornes, autonomie, coût, longs trajets.")
    return typo_page(page(titre, desc, rub.page, corps, "", indexable=bool(parus)))


def page_article(a: dict, rub: Rubrique, parus: list[dict]) -> str:
    prefixe = "../" * rub.dossier.count("/") + "../"
    i = parus.index(a)
    prec = parus[i - 1] if i > 0 else None
    suiv = parus[i + 1] if i + 1 < len(parus) else None
    img = rub.image(a)
    bref = "".join(f"<li>{esc(s)}</li>" for s in a.get("summary", []))
    chiffre = a.get("keyFigure") or {}
    chiffre_html = (f'\n        <p class="art-figure"><b>{esc(str(chiffre.get("value", "")))}</b><span>{esc(str(chiffre.get("label", "")))}</span></p>'
                    if chiffre.get("value") else "")
    sections = "".join(f"\n        <h2>{esc(s['title'])}</h2>\n        <p>{esc(s['body'])}</p>" for s in a["sections"] if s.get("title") and s.get("body"))
    prudence = f'\n        <p class="art-caution">{esc(a["caution"])}</p>' if a.get("caution") else ""
    nav = ""
    if prec or suiv:
        g = (f'<a class="prev" href="{prec["slug"]}.html"><span>Conseil précédent</span><b>{esc(prec["title"])}</b></a>' if prec else "<span></span>")
        d = (f'<a class="next" href="{suiv["slug"]}.html"><span>Conseil suivant</span><b>{esc(suiv["title"])}</b></a>' if suiv else "<span></span>")
        nav = f'\n      <nav class="art-nav" aria-label="Autres conseils">{g}{d}</nav>'
    appel = esc((a.get("cta") or {}).get("label") or "Comparer les stations autour de moi")
    corps = f"""  <main id="contenu" class="article">
    <article class="wrap art">
      <p class="meta"><a href="{prefixe}{rub.page}">Conseils</a> · {esc(a.get('category', 'Conseil'))}</p>
      <h1>{esc(a['title'])}</h1>
      <p class="art-lead">{esc(a.get('lead', ''))}</p>
      <p class="tip-meta"><time datetime="{a['publishAt']}">{date_fr(a['_date'], jour=True)}</time> · {a.get('readTimeMinutes', 3)}{NB}min de lecture</p>
      <figure class="art-fig reveal"><img src="{prefixe}{img}" width="960" height="540" decoding="async" alt=""></figure>
      <div class="art-body">
        <aside class="panel charter art-brief reveal" aria-label="En bref">
          <p class="lbl">En bref</p>
          <ul>{bref}</ul>
        </aside>{chiffre_html}{sections}{prudence}
      </div>
      <aside class="art-app reveal">
        <div>
          <p class="eyebrow">Dans l’application Et Clac</p>
          <p class="art-app-t">{appel}</p>
          <p class="art-app-s">Retrouvez dans l’application les stations et bornes proches de vous, avec leurs prix officiels et leur date de mise à jour.</p>
        </div>
        <a class="btn" href="{prefixe or './'}">Découvrir Et Clac
          {FLECHE}
        </a>
      </aside>{nav}
    </article>
  </main>
"""
    if a["slug"] == PREMIER_PLEIN:
        from string import Template
        modele = Template((ROOT / "tools" / "premier_plein.html").read_text(encoding="utf-8"))
        blocs = {f"{champ}{n}": esc(section[champ])
                 for n, section in enumerate(a["sections"], 1) for champ in ("title", "body")}
        corps = modele.substitute(blocs, lead=esc(a["lead"]), jour=date_fr(a["_date"]),
                                  date=a["publishAt"], photo=img, resume=bref, nav=nav, fleche=FLECHE)
    chemin = rub.url(a)
    titre = a["title"]
    description = a.get("lead", "")
    if a["slug"] == PREMIER_PLEIN:
        titre = "Comment comparer les prix des stations-service ?"
        description = ("Comparez le prix au litre, la distance et la date du prix. "
                       "Calculez l’écart sur votre plein pour savoir si la station moins chère vaut le détour.")
    ld = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "Article", "headline": typo(titre), "description": typo(description),
             "datePublished": a["publishAt"], "dateModified": MISES_A_JOUR.get(a["slug"], a["publishAt"]), "inLanguage": "fr-FR",
             "articleSection": a.get("category", "Conseil"), "keywords": ", ".join(a.get("tags", [])),
             "image": BASE + img, "mainEntityOfPage": BASE + chemin,
             "author": {"@type": "Organization", "name": "Et Clac", "url": BASE},
             "publisher": {"@type": "Organization", "name": "Et Clac", "url": BASE,
                           "logo": {"@type": "ImageObject", "url": BASE + "img/icone-512.png"}}},
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Et Clac", "item": BASE},
                {"@type": "ListItem", "position": 2, "name": f"Conseils {rub.nom.lower()}", "item": BASE + rub.page},
                {"@type": "ListItem", "position": 3, "name": typo(a["title"]), "item": BASE + chemin}]},
        ],
    }
    extra = '  <script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + "</script>\n"
    if a["slug"] == PREMIER_PLEIN:
        extra += '  <link rel="stylesheet" href="../magazine.css">\n  <script defer src="../plein.js"></script>\n'
    og = img if img.endswith(".webp") else "img/banniere.png"
    extra += f'  <meta property="article:published_time" content="{a["publishAt"]}">\n'
    return page(f"{titre} | Et Clac", description, chemin, corps, prefixe, extra, og, kind="article")


def typo_page(doc: str) -> str:
    """Applique la typographie aux textes fixes du gabarit (hors balises, scripts et styles)."""
    out, saut = [], None
    for part in re.split(r"(<[^>]+>)", doc):
        if part.startswith("<"):
            bas = part.lower()
            if saut is None and (bas.startswith("<script") or bas.startswith("<style")):
                saut = "</script" if bas.startswith("<script") else "</style"
            elif saut and bas.startswith(saut):
                saut = None
            out.append(part)
        else:
            out.append(part if saut else typo(part))
    return "".join(out)


def plan_du_site(rubriques: list[Rubrique], today: dt.date) -> str:
    lignes = [f"  <url><loc>{BASE}{p}</loc><lastmod>{d}</lastmod></url>" for p, d in PAGES_FIXES.items()]
    for rub in rubriques:
        parus = rub.parus(today)
        if not parus:
            continue
        maj = parus[-1]["publishAt"]
        lignes.append(f"  <url><loc>{BASE}{rub.page}</loc><lastmod>{maj}</lastmod></url>")
        lignes += [f"  <url><loc>{BASE}{rub.url(a)}</loc><lastmod>{MISES_A_JOUR.get(a['slug'], a['publishAt'])}</lastmod></url>" for a in parus]
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            + "\n".join(lignes) + "\n</urlset>\n")


def ecrire(chemin: Path, texte: str) -> bool:
    if chemin.exists() and chemin.read_text(encoding="utf-8") == texte:
        return False
    chemin.parent.mkdir(parents=True, exist_ok=True)
    chemin.write_text(texte, encoding="utf-8")
    return True


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--today", help="date simulée, AAAA-MM-JJ (prévisualisation)")
    args = ap.parse_args()
    if args.today:
        today = dt.date.fromisoformat(args.today)
    else:
        try:
            from zoneinfo import ZoneInfo
            today = dt.datetime.now(ZoneInfo("Europe/Paris")).date()
        except Exception:  # sans base de fuseaux : l'heure UTC + 1 h suffit pour un lundi matin
            today = (dt.datetime.utcnow() + dt.timedelta(hours=1)).date()

    th = Rubrique("thermique", "conseils-thermique.json", "conseils.html", "conseils", "img/conseils/dessin", "Thermique")
    ve = Rubrique("electrique", "conseils-electrique.json", "conseils-electrique.html", "conseils/electrique", "img/conseils/dessin-ve", "Électrique")
    modifies = []

    # Accueil : le bloc entre les deux repères.
    idx_path = ROOT / "index.html"
    idx = idx_path.read_text(encoding="utf-8")
    debut, fin = "<!-- conseils:debut -->", "<!-- conseils:fin -->"
    i, j = idx.index(debut) + len(debut), idx.index(fin)
    idx = idx[:i] + "\n        " + bloc_accueil(th, today) + "\n        " + idx[j:]
    if ecrire(idx_path, idx):
        modifies.append("index.html")

    for rub, autre in ((th, ve), (ve, th)):
        if ecrire(ROOT / rub.page, page_archive(rub, autre, today)):
            modifies.append(rub.page)
        parus = rub.parus(today)
        for a in parus:
            if ecrire(ROOT / rub.url(a), page_article(a, rub, parus)):
                modifies.append(rub.url(a))
    if ecrire(ROOT / "sitemap.xml", plan_du_site([th, ve], today)):
        modifies.append("sitemap.xml")
    print(f"Conseils au {today.isoformat()} : {len(th.parus(today))} thermiques, {len(ve.parus(today))} électriques parus ; "
          f"{len(modifies)} fichier(s) modifié(s).")
    for m in modifies[:12]:
        print("  ", m)


if __name__ == "__main__":
    main()
