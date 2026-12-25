"""Vérifie les URL indexables et le balisage des articles avant leur déploiement."""
import json
import re
import sys
from collections import deque
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit
from xml.etree import ElementTree

BASE = "https://moncocondouillet.github.io/pompio-site/"
NS = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}


class Page(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.meta = {}
        self.links = []
        self.canonicals = []
        self.headings = 0
        self.feed(source)

    def handle_starttag(self, tag, attributes):
        attributes = dict(attributes)
        if tag == "a" and "href" in attributes:
            self.links.append(attributes["href"])
        elif tag == "link" and attributes.get("rel") == "canonical":
            self.canonicals.append(attributes["href"])
        elif tag == "meta":
            key = attributes.get("name") or attributes.get("property")
            if key:
                self.meta[key] = attributes.get("content", "")
        elif tag == "h1":
            self.headings += 1


def main(root):
    sitemap = ElementTree.parse(root / "sitemap.xml")
    urls = [loc.text for loc in sitemap.findall("s:url/s:loc", NS)]
    assert urls and len(urls) == len(set(urls)), "Sitemap vide ou doublons"

    def path(url):
        return root / (url[len(BASE):] or "index.html")

    for item in root.rglob("*.html"):
        data = item.read_text(encoding="utf-8")
        assert not re.search(r"[\w.+-]+@gmail\.com", data, re.I), item

    robots_txt = (root / "robots.txt").read_text(encoding="utf-8")
    assert f"Sitemap: {BASE}sitemap.xml" in robots_txt, "robots.txt incomplet"
    manifest = json.loads((root / "site.webmanifest").read_text(encoding="utf-8"))
    assert manifest.get("name") and manifest.get("icons"), "site.webmanifest incomplet"
    feed = ElementTree.parse(root / "feed.xml")
    assert feed.findall("./channel/item"), "feed.xml vide"

    for url in urls:
        assert url.startswith(BASE), url
        source = path(url).read_text(encoding="utf-8")
        page = Page(source)
        assert page.canonicals == [url], url
        assert "noindex" not in page.meta.get("robots", ""), url
        assert page.headings == 1 and page.meta.get("description"), url
        for tag in ("og:title", "og:description", "og:image", "twitter:card"):
            assert page.meta.get(tag), f"{tag} manquant sur {url}"
        if url.startswith(BASE + "conseils/"):
            assert page.meta.get("og:type") == "article", url
            scripts = re.findall(r'<script type="application/ld\+json">(.*?)</script>', source, re.S)
            nodes = [node for script in scripts for node in json.loads(script).get("@graph", [])]
            article = next(node for node in nodes if node["@type"] == "Article")
            assert article["mainEntityOfPage"] == url, url
            assert article["datePublished"] == page.meta.get("article:published_time"), url
            assert article["image"].startswith(BASE) and path(article["image"]).is_file(), url
            assert not article["image"].endswith(".svg"), f"Image SVG dans JSON-LD Article : {url}"

    queue = deque([BASE])
    reached = set()
    while queue:
        url = queue.popleft()
        if url in reached:
            continue
        reached.add(url)
        for link in Page(path(url).read_text(encoding="utf-8")).links:
            target = urljoin(url, link).split("#", 1)[0].split("?", 1)[0]
            if target == BASE + "index.html":
                target = BASE
            if target.startswith(BASE) and urlsplit(target).path.endswith((".html", "/")) and path(target).is_file():
                queue.append(target)
    assert set(urls) <= reached, f"Pages isolées : {set(urls) - reached}"
    print(f"{len(urls)} URL canoniques accessibles depuis l’accueil et présentes dans le sitemap.")


if __name__ == "__main__":
    main(Path(sys.argv[1]))

