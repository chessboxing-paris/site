#!/usr/bin/env python3
"""Génère les pages du site à partir de src/. Lancer : python3 build.py"""
import json, re, pathlib

ROOT = pathlib.Path(__file__).parent
SRC = ROOT / "src"
DOMAIN = "https://chessboxingparis.com"
EMAIL = "contact@chessboxingparis.com"

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">\n'
         '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
         '<link href="https://fonts.googleapis.com/css2?family=Passion+One:wght@400;700&family=Roboto:wght@400;500;700&display=swap" rel="stylesheet">')

IG = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2.2c3.2 0 3.6 0 4.8.1 3.3.1 4.8 1.7 4.9 4.9.1 1.3.1 1.6.1 4.8s0 3.6-.1 4.8c-.1 3.2-1.7 4.8-4.9 4.9-1.3.1-1.6.1-4.8.1s-3.6 0-4.8-.1c-3.3-.1-4.8-1.7-4.9-4.9C2.2 15.6 2.2 15.2 2.2 12s0-3.6.1-4.8C2.4 3.9 3.9 2.4 7.2 2.3 8.4 2.2 8.8 2.2 12 2.2zm0 4.7a5.1 5.1 0 1 0 0 10.2 5.1 5.1 0 0 0 0-10.2zm0 8.4a3.3 3.3 0 1 1 0-6.6 3.3 3.3 0 0 1 0 6.6zm5.3-9.8a1.2 1.2 0 1 0 0 2.4 1.2 1.2 0 0 0 0-2.4z"/></svg>'
WA = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 18.2c-1.5 0-3-.4-4.3-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.3-.4.7-1.4.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5c-.2 0-.4.1-.7.3-.2.3-.9.9-.9 2.2s.9 2.5 1 2.7c.1.2 1.8 2.8 4.4 3.9 1.6.7 2.3.8 3.1.6.5-.1 1.5-.6 1.7-1.2.2-.6.2-1.1.2-1.2-.1-.1-.3-.2-.5-.3z"/></svg>'
BURGER = '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M2 4.75A.75.75 0 0 1 2.75 4h14.5a.75.75 0 0 1 0 1.5H2.75A.75.75 0 0 1 2 4.75zM2 10a.75.75 0 0 1 .75-.75h14.5a.75.75 0 0 1 0 1.5H2.75A.75.75 0 0 1 2 10zm0 5.25a.75.75 0 0 1 .75-.75h14.5a.75.75 0 0 1 0 1.5H2.75a.75.75 0 0 1-.75-.75z"/></svg>'

NAV = [("nos-salles", "Nos salles"), ("comp-titions-de-chessboxing", "Compétitions"),
       ("./#formules", "Formules"), ("./#contact", "Contact")]


def header(current):
    links = "".join(
        f'<a href="{h}"{" aria-current=\"page\"" if h == current else ""}>{t}</a>' for h, t in NAV)
    return f'''<a class="skip" href="#main">Aller au contenu</a>
<header class="top">
  <div class="wrap">
    <a class="logo" href="./"><img src="img/logo.png" alt="Chessboxing Paris" width="150" height="60"></a>
    <button class="burger" aria-label="Menu" aria-expanded="false">{BURGER}</button>
    <nav>
      {links}
      <span class="soc"><a href="https://instagram.com/chessboxingparis" target="_blank" rel="noopener" aria-label="Instagram">{IG}</a><a href="https://chat.whatsapp.com/HmdaGqhkMjO8ZLsoGLKDnB" target="_blank" rel="noopener" aria-label="WhatsApp">{WA}</a></span>
      <a class="btn" href="https://pendule.chessboxingparis.com/" target="_blank" rel="noopener">Teste notre pendule</a>
    </nav>
  </div>
</header>'''


FOOTER = f'''<footer class="foot">
  <div class="wrap">
    <img src="img/logo-carre.jpg" alt="Chessboxing Paris" width="110" height="110" loading="lazy">
    <div>
      <p>CHESSBOXING PARIS · Association loi 1901 · RNA W942010328<br>54 rue Jean‑Baptiste Pigalle, 75009 Paris</p>
      <p class="small">© 2019-2026 Chessboxing Paris. Tous droits réservés.</p>
    </div>
    <div class="links">
      <a href="mailto:{EMAIL}">{EMAIL}</a>
      <a href="https://instagram.com/chessboxingparis" target="_blank" rel="noopener">Instagram</a>
      <a href="https://leaderboard.chessboxingparis.com/" target="_blank" rel="noopener">Classement échecs</a>
      <a href="mentions-legales-2">Mentions légales</a>
    </div>
  </div>
</footer>
<script>
document.querySelector('.burger').onclick=function(){{var t=document.querySelector('.top');var o=t.classList.toggle('open');this.setAttribute('aria-expanded',o)}};
document.querySelectorAll('.top nav a').forEach(function(a){{a.addEventListener('click',function(){{document.querySelector('.top').classList.remove('open')}})}});
</script>'''


def page(slug, title, desc, body, css="", keywords="", jsonld=None, nav=None, og_type="website"):
    url = DOMAIN + ("/" + slug if slug else "/")
    ld = f'<script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False)}</script>\n' if jsonld else ""
    kw = f'<meta name="keywords" content="{keywords}">\n' if keywords else ""
    extra = f'<link rel="stylesheet" href="assets/{css}">\n' if css else ""
    html = f'''<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
{kw}<link rel="canonical" href="{url}">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="Chessboxing Paris">
<meta property="og:locale" content="fr_FR">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{DOMAIN}/img/og-image.jpg">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0b0b0c">
<link rel="icon" href="img/favicon.png" type="image/png">
<link rel="apple-touch-icon" href="img/apple-touch-icon.png">
{FONTS}
<link rel="stylesheet" href="assets/site.css">
{extra}{ld}</head>
<body>
{header(nav)}
<main id="main">
{body}
</main>
{FOOTER}
</body>
</html>
'''
    out = ROOT / ((slug or "index") + ".html")
    out.write_text(html, encoding="utf-8")
    print("écrit", out.name)


def embed(name):
    """Bloc HTML fait pour Durable -> contenu de page (images locales, liens internes)."""
    s = (SRC / name).read_text(encoding="utf-8")
    s = re.sub(r'<!--.*?-->\s*', '', s, count=1, flags=re.S)
    s = re.sub(r'<link [^>]*fonts\.(googleapis|gstatic)\.com[^>]*>\s*', '', s)
    s = re.sub(r'https://cdn\.jsdelivr\.net/gh/Lassolas/chessboxing_pendule@[0-9a-f]+/site/salles/', 'img/salles/', s)
    s = re.sub(r'https://cdn\.jsdelivr\.net/gh/Lassolas/chessboxing_pendule@[0-9a-f]+/site/competitions/', 'img/competitions/', s)
    s = re.sub(r'https://cdn\.jsdelivr\.net/gh/Lassolas/chessboxing_pendule@[0-9a-f]+/logo-glove\.png', 'img/logo-gant.png', s)
    s = s.replace('https://chessboxingparis.com/#68498da60573f056cf4cf4cf" target="_top"', './#formules"')
    s = s.replace('mailto:chessboxingparis@gmail.com', 'mailto:' + EMAIL)
    assert 'jsdelivr' not in s and '_top' not in s, name
    return s


KEYWORDS = "chessboxing, chess boxing, chessboxing Paris, club de chessboxing, échecs et boxe, club de boxe Paris, club d'échecs Paris, Intellectual Fight Club"

ORG = {
    "@context": "https://schema.org", "@type": "SportsOrganization",
    "name": "Chessboxing Paris", "alternateName": "CHESSBOXING PARIS",
    "url": DOMAIN + "/", "logo": DOMAIN + "/img/logo-carre.jpg", "sport": "Chessboxing",
    "foundingDate": "2019", "email": EMAIL,
    "description": "Association loi 1901 de chessboxing à Paris : entraînements de chessboxing, boxe anglaise, échecs et compétitions.",
    "address": {"@type": "PostalAddress", "streetAddress": "54 rue Jean-Baptiste Pigalle",
                "postalCode": "75009", "addressLocality": "Paris", "addressCountry": "FR"},
    "sameAs": ["https://instagram.com/chessboxingparis", "https://www.youtube.com/@ifc_tv"],
}

page("", "Chessboxing Paris",
     "Rejoignez le Chessboxing Paris, un club en plein essor qui rassemble vos passions : les échecs, la boxe, et ce sport unique et inédit qui combine les deux. Découvrez le chessboxing, sport inventé par Enki Bilal en 1992.",
     (SRC / "accueil.html").read_text(encoding="utf-8"), css="accueil.css", keywords=KEYWORDS, jsonld=ORG)

page("nos-salles", "Nos salles · Chessboxing Paris",
     "Où s'entraîner au chessboxing à Paris : le centre sportif Buffault (Paris 9e) le samedi et La Camilienne (Paris 12e) le dimanche matin.",
     embed("nos-salles.html"), keywords=KEYWORDS, nav="nos-salles")

page("comp-titions-de-chessboxing", "Les compétitions de chessboxing · Chessboxing Paris",
     "Galas, interclubs, Intellectual Fight Club, championnats du monde : les règles et le parcours des combattants de Chessboxing Paris en compétition.",
     embed("competitions.html"), keywords=KEYWORDS, nav="comp-titions-de-chessboxing")

page("mentions-legales-2", "Mentions légales · Chessboxing Paris",
     "Mentions légales du site de l'association CHESSBOXING PARIS.",
     (SRC / "mentions-legales.html").read_text(encoding="utf-8"), css="accueil.css")

# Sitemap
pages = ["", "nos-salles", "comp-titions-de-chessboxing", "mentions-legales-2"]
sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for p in pages:
    sm.append(f"  <url><loc>{DOMAIN}/{p}</loc></url>")
sm.append("</urlset>\n")
(ROOT / "sitemap.xml").write_text("\n".join(sm), encoding="utf-8")
print("écrit sitemap.xml")
