#!/usr/bin/env python3
"""Génère les pages du site à partir de src/. Lancer : python3 build.py"""
import json, re, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import accueil

ROOT = pathlib.Path(__file__).parent
SRC = ROOT / "src"
DOMAIN = "https://chessboxingparis.com"
EMAIL = "contact@chessboxingparis.com"

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">\n'
         '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
         '<link href="https://fonts.googleapis.com/css2?family=Passion+One:wght@400;700&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">')

IG = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2.2c3.2 0 3.6 0 4.8.1 3.3.1 4.8 1.7 4.9 4.9.1 1.3.1 1.6.1 4.8s0 3.6-.1 4.8c-.1 3.2-1.7 4.8-4.9 4.9-1.3.1-1.6.1-4.8.1s-3.6 0-4.8-.1c-3.3-.1-4.8-1.7-4.9-4.9C2.2 15.6 2.2 15.2 2.2 12s0-3.6.1-4.8C2.4 3.9 3.9 2.4 7.2 2.3 8.4 2.2 8.8 2.2 12 2.2zm0 4.7a5.1 5.1 0 1 0 0 10.2 5.1 5.1 0 0 0 0-10.2zm0 8.4a3.3 3.3 0 1 1 0-6.6 3.3 3.3 0 0 1 0 6.6zm5.3-9.8a1.2 1.2 0 1 0 0 2.4 1.2 1.2 0 0 0 0-2.4z"/></svg>'
WA = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 18.2c-1.5 0-3-.4-4.3-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.3-.4.7-1.4.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5c-.2 0-.4.1-.7.3-.2.3-.9.9-.9 2.2s.9 2.5 1 2.7c.1.2 1.8 2.8 4.4 3.9 1.6.7 2.3.8 3.1.6.5-.1 1.5-.6 1.7-1.2.2-.6.2-1.1.2-1.2-.1-.1-.3-.2-.5-.3z"/></svg>'
BURGER = '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M2 4.75A.75.75 0 0 1 2.75 4h14.5a.75.75 0 0 1 0 1.5H2.75A.75.75 0 0 1 2 4.75zM2 10a.75.75 0 0 1 .75-.75h14.5a.75.75 0 0 1 0 1.5H2.75A.75.75 0 0 1 2 10zm0 5.25a.75.75 0 0 1 .75-.75h14.5a.75.75 0 0 1 0 1.5H2.75a.75.75 0 0 1-.75-.75z"/></svg>'

VIE = [("vie-du-club/nos-salles", "Nos salles"), ("vie-du-club/nos-champions", "Nos champions"),
       ("vie-du-club/ig-chessboxingparis", "Notre Instagram"), ("vie-du-club/medias", "Médias")]
COMP = [("competitions/comp-titions-de-chessboxing", "Compétitions de chessboxing"), ("competitions/regles", "Règles"),
        ("competitions/calendrier", "Calendrier 2026-2027"), ("competitions/database", "Base de données"),
        ("competitions/wcbo-2026", "Worlds WCBO 2026")]

# Pages créées dans Pages CMS (content/nouvelles-pages/*.json), ajoutées au menu choisi
import unicodedata


def slug(t):
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-") or "page"


# Dossier = rubrique : nouvelles-pages/vie-du-club/, nouvelles-pages/competitions/, nouvelles-pages/ (hors menu)
NOUVELLES = []
DOSSIERS = [("vie-du-club", "Vie du club", "pages-vie-du-club"), ("competitions", "Compétitions", "pages-competitions"), ("", None, "pages-hors-menu")]
for dossier, rubrique, collection in DOSSIERS:
  for f in sorted((ROOT / "content" / "nouvelles-pages" / dossier).glob("*.json")):
    d = json.loads(f.read_text(encoding="utf-8"))
    if not d.get("titre"):
        continue
    d["menu"] = rubrique or d.get("menu")  # ancien champ « menu » pour les fichiers à la racine
    d["_collection"] = collection
    rub = {"Vie du club": ("vie-du-club/", VIE), "Compétitions": ("competitions/", COMP)}.get(d["menu"], ("", None))
    path = rub[0] + slug(d.get("adresse") or d["titre"])
    NOUVELLES.append((path, d, f.relative_to(ROOT).as_posix()))
    if rub[1] is not None and not any(h == path for h, _ in rub[1]):
        rub[1].append((path, d["titre"]))


def header(current, p):
    def grp(label, items):
        sub = "".join(f'<a href="{p}{h}"{" aria-current=\"page\"" if h == current else ""}>{t}</a>' for h, t in items)
        on = " s-on" if any(h == current for h, _ in items) else ""
        return f'<div class="s-grp{on}"><button type="button" class="s-gl" aria-expanded="false">{label}</button><div class="s-sub">{sub}</div></div>'
    return f'''<a class="s-skip" href="#main">Aller au contenu</a>
<header class="s-top">
  <div class="s-wrap">
    <a class="s-logo" href="{p}./"><img src="{p}img/logo-horizontal.png" alt="Chessboxing Paris" width="176" height="28"></a>
    <button class="s-burger" aria-label="Menu" aria-expanded="false">{BURGER}</button>
    <nav>
      {grp("Vie du club", VIE)}
      {grp("Compétitions", COMP)}
      <a href="{p}nos-formules"{" aria-current=\"page\"" if current == "nos-formules" else ""}>Formules</a>
      <a href="{p}./#contact">Contact</a>
      <span class="s-soc"><a href="https://instagram.com/chessboxingparis" target="_blank" rel="noopener" aria-label="Instagram">{IG}</a><a href="https://chat.whatsapp.com/HmdaGqhkMjO8ZLsoGLKDnB" target="_blank" rel="noopener" aria-label="WhatsApp">{WA}</a></span>
      <a href="https://pendule.chessboxingparis.com/" target="_blank" rel="noopener">Pendule</a>
      <a class="s-btn" href="https://espace.chessboxingparis.com/">Espace membre</a>
    </nav>
  </div>
</header>'''


def footer(p):
    return f'''<footer class="s-foot">
  <div class="s-wrap">
    <img src="{p}img/logo-carre.jpg" alt="Chessboxing Paris" width="110" height="110" loading="lazy">
    <div>
      <p>CHESSBOXING PARIS · Association loi 1901 · RNA W942010328<br>54 rue Jean‑Baptiste Pigalle, 75009 Paris</p>
      <p class="s-small">© 2019-2026 Chessboxing Paris. Tous droits réservés.</p>
    </div>
    <div class="s-links">
      <a href="mailto:{EMAIL}">{EMAIL}</a>
      <a href="https://instagram.com/chessboxingparis" target="_blank" rel="noopener">Instagram</a>
      <a href="https://leaderboard.chessboxingparis.com/" target="_blank" rel="noopener">Classement échecs</a>
      <a href="{p}mentions-legales-2">Mentions légales</a>
    </div>
  </div>
</footer>
<script>
document.querySelector('.s-burger').onclick=function(){{var t=document.querySelector('.s-top');var o=t.classList.toggle('s-open');this.setAttribute('aria-expanded',o)}};
document.querySelectorAll('.s-top nav a').forEach(function(a){{a.addEventListener('click',function(){{document.querySelector('.s-top').classList.remove('s-open');document.querySelectorAll('.s-grp.s-open').forEach(function(g){{g.classList.remove('s-open');var b=g.querySelector('.s-gl');if(b)b.setAttribute('aria-expanded','false')}})}})}});
(function(){{var gs=document.querySelectorAll('.s-grp');function closeAll(except){{gs.forEach(function(g){{if(g===except)return;g.classList.remove('s-open');var b=g.querySelector('.s-gl');if(b)b.setAttribute('aria-expanded','false')}})}}gs.forEach(function(g){{var b=g.querySelector('.s-gl');if(!b)return;b.addEventListener('click',function(e){{e.stopPropagation();var o=g.classList.toggle('s-open');b.setAttribute('aria-expanded',o);if(o)closeAll(g)}})}});document.addEventListener('click',function(e){{if(!e.target.closest('.s-grp'))closeAll()}});document.addEventListener('keydown',function(e){{if(e.key==='Escape'){{closeAll();var t=document.querySelector('.s-top');if(t&&t.classList.contains('s-open')){{t.classList.remove('s-open');var bg=document.querySelector('.s-burger');if(bg)bg.setAttribute('aria-expanded','false')}}}}}})}})();
(function(){{var h=location.hash,stop=false;if(!h||h.length<2)return;function go(){{if(stop)return;var t=document.getElementById(decodeURIComponent(h.slice(1)));if(t)t.scrollIntoView()}}['wheel','touchstart','keydown'].forEach(function(e){{addEventListener(e,function(){{stop=true}},{{once:true,passive:true}})}});addEventListener('load',function(){{go();setTimeout(go,400);setTimeout(go,1200)}})}})();
</script>'''


SITEMAP = []


def version_assets(html):
    """Ajoute ?v=<empreinte> aux CSS et JS du site : un téléphone recharge le fichier dès qu'il change."""
    import hashlib
    def v(m):
        f = ROOT / "assets" / m.group(2)
        if not f.exists():
            return m.group(0)
        return f'{m.group(1)}assets/{m.group(2)}?v={hashlib.sha1(f.read_bytes()).hexdigest()[:8]}"'
    return re.sub(r'((?:href|src)="[^"]*?)assets/([\w./-]+\.(?:css|js))"', v, html)


def page(path, title, desc, body, css="", keywords="", jsonld=None, index=False, own=True, cms=None):
    """path = URL sans slash initial ('' = accueil). index=True -> path/index.html (URL path/)."""
    depth = path.count("/") + (1 if index else 0)
    p = "../" * depth
    body = body.replace("{{P}}", p)
    if own:
        body = f'<div class="s-c">\n{body}\n</div>'
    url = DOMAIN + "/" + path + ("/" if index and path else "")
    ld = f'<script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False)}</script>\n' if jsonld else ""
    kw = f'<meta name="keywords" content="{keywords}">\n' if keywords else ""
    extra = f'<link rel="stylesheet" href="{p}assets/{css}">\n' if css else ""
    if cms:  # cms = (adresse dans Pages CMS, fichier de correspondance des champs ou None)
        extra += f'<meta name="cms" content="{cms[0]}" data-carte="{p + "assets/cms/" + cms[1] + ".json" if cms[1] else ""}">\n'
    extra += f'<script src="{p}assets/edition.js" defer></script>\n'
    html = f'''<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
{kw}<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Chessboxing Paris">
<meta property="og:locale" content="fr_FR">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{DOMAIN}/img/og-image.jpg">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0b0b0c">
<link rel="icon" href="{p}img/favicon.png" type="image/png">
<link rel="apple-touch-icon" href="{p}img/apple-touch-icon.png">
{FONTS}
<link rel="stylesheet" href="{p}assets/site.css">
{extra}{ld}</head>
<body>
{header(path, p)}
<main id="main">
{body}
</main>
{footer(p)}
</body>
</html>
'''
    out = ROOT / (path + "/index.html" if index and path else (path or "index") + ".html")
    out.parent.mkdir(parents=True, exist_ok=True)
    html = version_assets(html)
    out.write_text(html, encoding="utf-8")
    SITEMAP.append(url)
    print("écrit", out.relative_to(ROOT))


CMS_FICHIERS = {"vie-du-club-nos-salles": "nos-salles", "vie-du-club-nos-champions": "nos-champions",
                "competitions-comp-titions-de-chessboxing": "competitions-de-chessboxing", "competitions-regles": "regles",
                "competitions-calendrier": "calendrier", "competitions-database": "database", "competitions-wcbo-2026": "wcbo-2026"}


def ecrire_carte(stem, carte):
    d = ROOT / "assets" / "cms"
    d.mkdir(parents=True, exist_ok=True)
    (d / f"{stem}.json").write_text(json.dumps(carte, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


def textes(name):
    """Modèle src/pages/X.html + textes content/pages/X.json (modifiables dans Pages CMS)."""
    tpl = (SRC / "pages" / name).read_text(encoding="utf-8")
    data = json.loads((ROOT / "content" / "pages" / name.replace(".html", ".json")).read_text(encoding="utf-8"))
    vals = {k: v for sec in data.values() for k, v in sec.items()}

    # Mode édition : repères invisibles pour retrouver chaque champ dans Pages CMS (assets/edition.js)
    stem = name.replace(".html", "")
    champs = json.loads((ROOT / "outils" / "champs" / f"{stem}.json").read_text(encoding="utf-8"))
    carte = {c["name"]: [sec["label"], c["label"], ("P" + c["name"][1:]) if c["name"].startswith("i") else c["name"].upper()]
             for sec in champs for c in sec["fields"]}
    ecrire_carte(stem, carte)

    def val(m):
        v = vals.get(m.group(1)) or ""
        return f"<!--c:{m.group(1)}-->" + re.sub(r'&(?![A-Za-z]+;|#[0-9]+;|#x[0-9a-fA-F]+;)', '&amp;', v)
    out = re.sub(r'\{\{T:(t[0-9]+)\}\}', val, tpl)
    out = re.sub(r'src="\{\{I:(i[0-9]+)\}\}"', lambda m: f'data-cms="{m.group(1)}" src="{{{{P}}}}' + (vals.get(m.group(1)) or "").lstrip("/") + '"', out)
    out = re.sub(r'\{\{I:(i[0-9]+)\}\}', lambda m: "{{P}}" + (vals.get(m.group(1)) or "").lstrip("/"), out)
    return embed(name, out)


def embed(name, s=None):
    """Bloc HTML collé dans Durable -> contenu de page (images locales, liens relatifs)."""
    if s is None:
        s = (SRC / "embeds" / name).read_text(encoding="utf-8")
    s = re.sub(r'<link [^>]*fonts\.(googleapis|gstatic)\.com[^>]*>\s*', '', s)
    s = re.sub(r'https://cdn\.jsdelivr\.net/gh/Lassolas/chessboxing_pendule@[0-9a-f]+/site/(salles|competitions)/', r'{{P}}img/\1/', s)
    s = re.sub(r'https://cdn\.jsdelivr\.net/gh/Lassolas/chessboxing_pendule@[0-9a-f]+/logo-glove\.png', '{{P}}img/logo-gant.png', s)
    s = re.sub(r'https://lh3\.googleusercontent\.com/d/([A-Za-z0-9_-]+)(=[a-z0-9-]+)?', r'{{P}}img/drive/\1.jpg', s)
    s = re.sub(r'https://drive\.google\.com/thumbnail\?id=([A-Za-z0-9_-]+)(&(amp;)?sz=[a-z0-9-]+)?', r'{{P}}img/drive/\1.jpg', s)
    s = s.replace('https://lh7-rt.googleusercontent.com/docsz/AD_4nXcuQJWKFOfSh1Kzyk9MllFmCC_9mSVOHNA5KosUb7HrdZVOvPkSGbYGV5esWquXvHHwxYhQuW8sTchad6kobu0cmJvJojO8iufS60d2ufajoN2_aSQ8TFRx0csc-23cyXy9F8n8cNeF6TAK-9MPuA=s1200?key=c0ZYO3j-QTgBTQJUoOaFFQ', '{{P}}img/drive/docs-1.jpg')
    s = s.replace('https://lh7-rt.googleusercontent.com/docsz/AD_4nXd376Mga9Jnu64GtYuV_lBKsgI4vRnHMsZpD_u5c-EORbUa6c_pS4ZXbZrBvXl8DU56cvOP_lliqy2XVdH9nTR3He02v9iE6MV_x7U9d9jyaM9AszTcYr71s7pGdoToOaCryHyGshDMAkPi_VEJIFk=s1200?key=c0ZYO3j-QTgBTQJUoOaFFQ', '{{P}}img/drive/docs-2.jpg')
    s = s.replace('https://chessboxingparis.com/#68498da60573f056cf4cf4cf', '{{P}}nos-formules')
    s = re.sub(r'https://(www\.)?chessboxingparis\.com/([^"\'\s#)]*)', lambda m: '{{P}}' + (m.group(2) or './'), s)
    s = s.replace(' target="_top"', '')
    s = s.replace('mailto:chessboxingparis@gmail.com', 'mailto:' + EMAIL)
    for bad in (r'jsdelivr', r'googleusercontent\.com/d', r'thumbnail\?id=[A-Za-z0-9]', r'chessboxingparis\.com/'):
        assert not re.search(bad, s), (name, bad)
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


def hub(title, items):
    links = "".join(f'<a class="s-btn s-ghost" href="{{{{P}}}}{h}">{t}</a>' for h, t in items)
    return f'<section><div class="s-wrap"><h1 style="font-size:clamp(48px,8vw,96px);margin-bottom:30px">{title}</h1><div class="s-btns">{links}</div></div></section>'


INSTA = ["DgBxs0eop31", "Dco3VckN-U9", "DcGhNyChSfr", "DbprEt3NckY", "DbV0cu9NyF9", "Dazqix5tEJd"]
insta = ('<section><div class="s-wrap"><div class="s-kick">Instagram</div>'
         '<h1 style="font-size:clamp(48px,8vw,96px);margin:10px 0 20px">Suivez la vie du club</h1>'
         '<p><a class="s-btn" href="https://www.instagram.com/chessboxingparis/" target="_blank" rel="noopener">@chessboxingparis</a></p>'
         '<div class="s-insta">' + "".join(
             f'<blockquote class="instagram-media" data-instgrm-permalink="https://www.instagram.com/p/{c}/" data-instgrm-version="14"><a href="https://www.instagram.com/p/{c}/" target="_blank" rel="noopener">Voir la publication sur Instagram</a></blockquote>'
             for c in INSTA) + '</div></div></section>\n<script async src="https://www.instagram.com/embed.js"></script>')

# --- Pages ---
try:
    import yaml  # facultatif : libellés des blocs de l'accueil pour le mode édition
    _acc = yaml.safe_load((ROOT / ".pages.yml").read_text(encoding="utf-8"))["content"][0]["fields"]
    ecrire_carte("accueil", {f["name"]: [f.get("label", f["name"]), ""] for f in _acc})
except Exception:
    pass

page("", "Chessboxing Paris",
     "Rejoignez le Chessboxing Paris, un club en plein essor qui rassemble vos passions : les échecs, la boxe, et ce sport unique et inédit qui combine les deux. Découvrez le chessboxing, sport inventé par Enki Bilal en 1992.",
     accueil.render(json.loads((ROOT / "content" / "accueil.json").read_text(encoding="utf-8"))), css="accueil.css", keywords=KEYWORDS, jsonld=ORG, cms=("file/accueil", "accueil"))

_acc_data = json.loads((ROOT / "content" / "accueil.json").read_text(encoding="utf-8"))
page("nos-formules", "Nos formules et tarifs · Chessboxing Paris",
     "Formules et tarifs du club Chessboxing Paris : Chauffe Marcel pour découvrir, Chessboxer et Ultimate à l'année, tarifs réduits et en couple.",
     accueil.formules(_acc_data["formules"]), css="accueil.css", keywords=KEYWORDS, cms=("file/accueil", "accueil"))

page("vie-du-club", "Vie du club · Chessboxing Paris", "Salles, champions et actualités du club Chessboxing Paris.",
     hub("Vie du club", VIE), css="accueil.css", index=True)
page("vie-du-club/nos-salles", "Nos salles · Chessboxing Paris",
     "Où s'entraîner au chessboxing à Paris : le centre sportif Buffault (Paris 9e) le samedi et La Camilienne (Paris 12e) le dimanche matin.",
     textes("vie-du-club-nos-salles.html"), keywords=KEYWORDS, own=False, cms=("file/" + CMS_FICHIERS["vie-du-club-nos-salles"], "vie-du-club-nos-salles"))
page("vie-du-club/nos-champions", "Nos champions du monde · Chessboxing Paris",
     "Depuis 2022, Chessboxing Paris a formé plusieurs championnes et champions du monde de chessboxing WCBO. Retour en images sur leurs titres.",
     textes("vie-du-club-nos-champions.html"), keywords=KEYWORDS, own=False, cms=("file/" + CMS_FICHIERS["vie-du-club-nos-champions"], "vie-du-club-nos-champions"))
page("vie-du-club/ig-chessboxingparis", "Notre Instagram · Chessboxing Paris",
     "Suivez la vie du club Chessboxing Paris sur Instagram : entraînements, combats et coulisses.", insta, css="accueil.css")

page("competitions", "Compétitions · Chessboxing Paris", "Compétitions, règles, calendrier et résultats du chessboxing pour les combattants de Chessboxing Paris.",
     hub("Compétitions", COMP), css="accueil.css", index=True)
page("competitions/comp-titions-de-chessboxing", "Les compétitions de chessboxing · Chessboxing Paris",
     "Galas, interclubs, Intellectual Fight Club, championnats du monde : le parcours des combattants de Chessboxing Paris en compétition.",
     textes("competitions-comp-titions-de-chessboxing.html"), keywords=KEYWORDS, own=False, cms=("file/" + CMS_FICHIERS["competitions-comp-titions-de-chessboxing"], "competitions-comp-titions-de-chessboxing"))
page("competitions/regles", "Règles du chessboxing · Chessboxing Paris",
     "Les règles du chessboxing : rounds d'échecs et de boxe, temps de jeu, catégories, comptes et avertissements.",
     textes("competitions-regles.html"), keywords=KEYWORDS, own=False, cms=("file/" + CMS_FICHIERS["competitions-regles"], "competitions-regles"))
page("competitions/calendrier", "Calendrier des compétitions 2026-2027 · Chessboxing Paris",
     "Le calendrier 2026-2027 des compétitions de chessboxing : galas, interclubs, Intellectual Fight Club et championnats.",
     textes("competitions-calendrier.html"), keywords=KEYWORDS, own=False, cms=("file/" + CMS_FICHIERS["competitions-calendrier"], "competitions-calendrier"))
page("competitions/database", "Base de données des combattants · Chessboxing Paris",
     "Les combattants de Chessboxing Paris et leurs résultats en compétition de chessboxing.",
     textes("competitions-database.html"), keywords=KEYWORDS, own=False, cms=("file/" + CMS_FICHIERS["competitions-database"], "competitions-database"))
page("competitions/wcbo-2026", "Championnats du monde WCBO 2026 · Chessboxing Paris",
     "Championnats du monde de chessboxing WCBO 2026 à Istanbul : tableaux et résultats.",
     textes("competitions-wcbo-2026.html"), keywords=KEYWORDS, own=False, cms=("file/" + CMS_FICHIERS["competitions-wcbo-2026"], "competitions-wcbo-2026"))

GEN = ROOT / "outils" / "pages-generees.txt"
avant = set(GEN.read_text().split()) if GEN.exists() else set()
faites = []
for path, d, fichier in NOUVELLES:
    if (ROOT / (path + ".html")).exists() and path + ".html" not in avant:
        print("ignorée (adresse déjà prise) :", path)
        continue
    photo = f'<img src="{accueil.img(d["photo"])}" alt="" style="width:100%;border-radius:14px;margin:0 0 30px">' if d.get("photo") else ""
    contenu = re.sub(r'(src|href)="/?(img/)', r'\1="{{P}}\2', accueil.rich(d.get("contenu") or ""))
    fond = " s-noir" if d.get("fond_noir") else ""
    corps = (f'<section class="s-texte s-libre{fond}" data-cms="page"><div class="s-wrap s-col"><div class="s-kick">{accueil.e(d.get("menu") if d.get("menu") in ("Vie du club", "Compétitions") else "Chessboxing Paris")}</div>'
             f'<h1 style="font-size:clamp(44px,7vw,84px);margin:10px 0 26px">{accueil.e(d["titre"])}</h1>{photo}{contenu}</div></section>')
    bloc = (d.get("html") or "").strip()
    if bloc:  # page faite d'un bloc HTML complet (embed) : affiché tel quel, sans titre ajouté
        bloc = re.sub(r'(src|href)="/?(img/)', r'\1="{{P}}\2', bloc)
        bloc = re.sub(r'https://(www\.)?chessboxingparis\.com/([^"\'\s#)]*)', lambda m: '{{P}}' + (m.group(2) or './'), bloc)
        corps = f'<div data-cms="page">{bloc}</div>'
    page(path, d["titre"] + " · Chessboxing Paris", accueil.e(d.get("description") or d["titre"]), corps, css="accueil.css", keywords=KEYWORDS,
         cms=("collection/" + d["_collection"] + "/entry/" + fichier, None), own=not bloc)
    faites.append(path + ".html")
for vieille in avant - set(faites):
    (ROOT / vieille).unlink(missing_ok=True)
    print("supprimée", vieille)
GEN.write_text("".join(x + "\n" for x in sorted(faites)))

# Page Médias (content/medias.json, éditée dans Pages CMS)
MOIS = "janv. févr. mars avr. mai juin juil. août sept. oct. nov. déc.".split()


def medias_html():
    d = json.loads((ROOT / "content" / "medias.json").read_text(encoding="utf-8"))
    e = accueil.e
    liens = sorted(d.get("liens") or [], key=lambda x: x.get("date") or "", reverse=True)
    def quand(x):
        y, m = (x.get("date") or "0000-00")[:7].split("-")
        return f"{MOIS[int(m) - 1]} {y}" if m != "00" else y
    def yt(u):
        m = re.search(r"(?:v=|youtu\.be/|shorts/)([A-Za-z0-9_-]{11})", u or "")
        return m.group(1) if m else None
    blocs = ""
    for typ, titre in (("Presse", "Presse"), ("Vidéo", "Vidéos"), ("Podcast", "Podcasts"), ("Instagram", "Instagram")):
        items = [x for x in liens if x.get("type") == typ]
        if not items:
            continue
        cartes = ""
        for x in items:
            v = yt(x.get("lien"))
            src = f"https://i.ytimg.com/vi/{v}/hqdefault.jpg" if v else (x.get("image") or "")
            if src and not src.startswith("http"):
                src = accueil.img(src)
            # repli : le nom du média sur fond sombre, visible si l'image manque ou ne charge pas
            vign = (f'<span class="m-i m-{typ[:3].lower()}"><span class="m-f">{e(x.get("media"))}</span>'
                    + (f'<img src="{e(src)}" alt="" loading="lazy" referrerpolicy="no-referrer" onerror="this.remove()">' if src else "")
                    + ("<span class=\"m-p\" aria-hidden=\"true\">&#9654;</span>" if v else "") + "</span>")
            cartes += (f'<a class="m-c" href="{e(x.get("lien"))}" target="_blank" rel="noopener">{vign}<span class="m-t">'
                       f'<span class="m-o">{e(x.get("media"))} · {quand(x)}</span><strong>{e(x.get("titre"))}</strong>'
                       f'<span class="m-q">{e(x.get("qui"))}</span></span></a>')
        blocs += f'<h2>{titre} <span class="m-n">{len(items)}</span></h2><div class="m-g">{cartes}</div>'
    style = ("<style>.m-s{background:var(--bg);color:var(--text)}.m-s h1,.m-s h2{color:var(--fort)}.m-s p{color:var(--doux)}"
             ".m-g{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,260px),1fr));gap:18px;margin:0 0 44px}"
             ".m-c{display:flex;flex-direction:column;background:var(--surf);border:1px solid var(--line);box-shadow:var(--ombre);border-radius:14px;overflow:hidden;color:var(--text)!important;text-decoration:none!important;transition:transform .15s,border-color .15s}"
             ".m-c:hover{transform:translateY(-3px);border-color:var(--or)}"
             ".m-i{position:relative;display:block;aspect-ratio:16/9;background:linear-gradient(135deg,#25221d,#0f0f10);overflow:hidden}"
             ".m-ins{background:linear-gradient(135deg,#833ab4,#c13584 45%,#f77737)}.m-pod{background:linear-gradient(135deg,#3a2a10,#0f0f10)}"
             ".m-f{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;padding:16px;text-align:center;font-family:\"Passion One\",Impact,sans-serif;font-size:28px;line-height:1.05;color:var(--or)}"
             ".m-ins .m-f{color:#fff}.m-i img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;border-radius:0}"
             ".m-p{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);width:54px;height:54px;border-radius:50%;background:rgba(11,11,12,.75);color:var(--or);display:flex;align-items:center;justify-content:center;font-size:20px;padding-left:4px}"
             ".m-t{display:flex;flex-direction:column;gap:6px;padding:16px 18px 18px}.m-t strong{font-size:17px;line-height:1.3;color:#fff}"
             ".m-o{font-size:12px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:var(--or-t)}"
             ".m-q{font-size:14px;color:var(--doux)}.m-n{font-size:.5em;color:var(--or-t);vertical-align:middle}</style>")
    return (f'<section class="s-texte s-libre m-s" data-cms="page"><div class="s-wrap"><div><div class="s-kick">Vie du club</div>'
            f'<h1 style="font-size:clamp(44px,7vw,84px);margin:10px 0 18px">{e(d.get("titre") or "Médias")}</h1>'
            f'<p style="margin:0 0 30px">{e(d.get("intro"))}</p>{style}{blocs}</div></div></section>')


page("vie-du-club/medias", "Médias · Chessboxing Paris", accueil.e(json.loads((ROOT / "content" / "medias.json").read_text(encoding="utf-8")).get("description") or "Médias"),
     medias_html(), css="accueil.css", keywords=KEYWORDS, cms=("file/medias", None))

page("mentions-legales-2", "Mentions légales · Chessboxing Paris",
     "Mentions légales du site de l'association CHESSBOXING PARIS.",
     (SRC / "mentions-legales.html").read_text(encoding="utf-8"), css="accueil.css", cms=("file/mentions", None))

sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
sm += [f"  <url><loc>{u}</loc></url>" for u in SITEMAP]
sm.append("</urlset>\n")
(ROOT / "sitemap.xml").write_text("\n".join(sm), encoding="utf-8")
print("écrit sitemap.xml")
