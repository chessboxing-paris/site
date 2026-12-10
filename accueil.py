"""Construit le HTML de l'accueil à partir de content/accueil.json (édité dans Pages CMS)."""
import html as H


def e(s):
    return H.escape(s or "", quote=True)


def rich(s):
    """Texte riche : HTML tel quel ; texte simple -> paragraphes."""
    s = (s or "").strip()
    if "<" in s:
        return s
    return "".join(f"<p>{e(par).replace(chr(10), '<br>')}</p>" for par in s.split("\n\n") if par.strip())


def img(path):
    return "{{P}}" + (path or "").lstrip("/")


def link(url):
    url = url or "#"
    return url if url.startswith(("http", "mailto:", "#", "tel:")) else "{{P}}" + url.lstrip("/")


def ext(url):
    return ' target="_blank" rel="noopener"' if (url or "").startswith("http") else ""


def btn(b, cls="s-btn"):
    return f'<a class="{cls}" href="{link(b["lien"])}"{ext(b["lien"])}>{e(b["texte"])}</a>'


JOURS = ["Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi", "Samedi", "Dimanche"]
DISCIPLINES = {"boxe": ("Focus boxe", "#d9917f"), "echecs": ("Focus échecs", "#8fb3d9"), "chessboxing": ("Focus chessboxing", "#F2B54F")}


def planning(p):
    """Semaine type rendue en grille (une colonne par jour), à partir de planning.seances."""
    cols = []
    for j in JOURS:
        ss = sorted((x for x in p["seances"] if x.get("jour") == j), key=lambda x: x.get("debut", ""))
        cartes = "".join(
            f'<div class="s-seance s-{e(x.get("discipline", ""))}"><strong>{e(x.get("titre"))}</strong>'
            f'<span class="s-h">{e(x.get("debut"))}–{e(x.get("fin"))}</span><br><span class="s-l">{e(x.get("lieu"))}</span></div>'
            for x in ss)
        cols.append(f'<div class="s-jour{"" if ss else " s-vide"}"><h3>{j}</h3>{cartes}</div>')
    leg = "".join(f'<span style="--c:{c}">{n}</span>' for n, c in DISCIPLINES.values())
    titre = f'<h2>{e(p.get("titre") or "Le planning")}</h2>'
    intro = f'<p class="s-intro">{e(p["intro"])}</p>' if p.get("intro") else ""
    return f'{titre}{intro}<div class="s-semaine">{"".join(cols)}</div><div class="s-legende">{leg}</div>'


def _euros(t):
    try:
        return float(str(t or "").replace("€", "").replace("\u202f", "").replace(" ", "").replace(",", "."))
    except ValueError:
        return 0.0


def plein_html(fo):
    """Full-season price struck through before the mid-season price (« réduit de réduit » on the cards)."""
    return f"<s>{e(fo['prix_plein'])}</s>" if fo.get("prix_plein") else ""


def eco_html(fo):
    save = _euros(fo.get("prix_plein")) - _euros(fo.get("prix"))
    return f'<em class="s-eco">−{int(save) if save == int(save) else save} €</em>' if fo.get("prix_plein") and save > 0 else ""


def formules(f):
    """Page « Nos formules » (données : content/accueil.json, bloc formules)."""
    arts = []
    for fo in f["liste"]:
        top = fo.get("mise_en_avant")
        li = "".join(f"<li>{e(x)}</li>" for x in fo.get("points", []))
        arts.append(f'<article{" class=\"s-top-choix\"" if top else ""}>' + ('<div class="s-badge">Populaire</div>' if top else "")
                    + f'<h3>{e(fo["nom"])}</h3><div class="s-p" data-normal="{e(fo["prix"])}" data-duree="{e(fo["duree"])}"'
                    + (f' data-reduit="{e(fo["prix_reduit"])}"' if fo.get("prix_reduit") else "")
                    + (f' data-couple="{e(fo["prix_couple"])}"' if fo.get("prix_couple") else "")
                    + (f' data-plein="{e(fo["prix_plein"])}"' if fo.get("prix_plein") else "")
                    + f'>{plein_html(fo)}<b>{e(fo["prix"])}</b>{eco_html(fo)}<span>{e(fo["duree"])}</span></div>'
                    + (f'<p>{e(fo["texte"])}</p>' if fo.get("texte") else "") + f'<ul>{li}</ul>'
                    + f'<a class="s-btn{"" if top else " s-ghost"}" href="{link(fo["lien"])}"{ext(fo["lien"])}>Adhérer</a></article>')
    return (f'<section data-cms="formules" class="s-tarifs" id="formules"><div class="s-wrap"><div class="s-kick">Nos formules</div><h1 style="font-size:clamp(44px,7vw,84px);margin:10px 0 18px">{e(f["titre"])}</h1><p class="s-intro">{e(f["intro"])}</p>'
            f'<div class="s-tarif-choix" role="group" aria-label="Afficher les tarifs" hidden>'
            f'<button type="button" data-tarif="normal" aria-pressed="true">Plein tarif</button>'
            f'<button type="button" data-tarif="reduit" aria-pressed="false">Tarif réduit<small>étudiant·e, chômeur·se, femme</small></button>'
            f'<button type="button" data-tarif="couple" aria-pressed="false">En couple<small>prix pour 2 abonnements</small></button></div>'
            f'<div class="s-prix">{"".join(arts)}</div>{f'<p class="s-note">{e(f["note"])}</p>' if f.get("note") else ""}</div><script src="{{{{P}}}}assets/tarifs.js" defer></script></section>')


def render(d):
    h, i, s, c, es = d["hero"], d["infos"], d["services"], d["champions"], d["essor"]
    out = ["<script>if(/^#(formules|68498da60573f056cf4cf4cf)$/.test(location.hash))location.replace('{{P}}nos-formules')</script>"]
    out.append(f'''<section data-cms="hero" class="s-hero">
  <div class="s-wrap">
    <div class="s-pan">
      <div class="s-kick">{e(h["accroche"])}</div>
      <h1>{e(h["titre"])}</h1>
      <p>{e(h["texte"]).replace(chr(10), "<br>")}</p>
      <div class="s-btns"><a class="s-btn" href="{{P}}nos-formules">{e(h["bouton"])}</a><a class="s-btn s-ghost" href="#planning">Voir le planning</a></div>
    </div>
    <figure class="s-photo"><img src="{img(h["image"])}" alt="{e(h["image_alt"])}" fetchpriority="high"></figure>
  </div>
</section>''')
    pts = "".join(f"<li>{e(p)}</li>" for p in i["points"])
    bts = "".join(btn(b, "s-btn" if k == 0 else "s-btn s-ghost") for k, b in enumerate(i.get("boutons", [])))
    out.append(f'<section data-cms="infos" class="s-infos"><div class="s-wrap"><div><h2>{e(i["titre"])}</h2><ul>{pts}</ul><div class="s-btns">{bts}</div></div></div></section>')
    out.append(f'<section data-cms="presentation" class="s-texte"><div class="s-wrap s-col"><h2>{e(d["presentation"]["titre"])}</h2>{rich(d["presentation"]["texte"])}</div></section>')
    p = d["planning"]
    if p.get("seances"):
        out.append(f'<section data-cms="planning" class="s-planning" id="planning"><div class="s-wrap">{planning(p)}</div></section>')
    elif p.get("image"):
        out.append(f'<section data-cms="planning" class="s-planning" id="planning"><div class="s-wrap"><img src="{img(p["image"])}" alt="{e(p["image_alt"])}" loading="lazy"></div></section>')
    out.append(f'<section data-cms="histoire" class="s-texte s-noir"><div class="s-wrap s-col"><h2>{e(d["histoire"]["titre"])}</h2>{rich(d["histoire"]["texte"])}</div></section>')
    cards = "".join(
        f'<article><img src="{img(k["image"])}" alt="{e(k["image_alt"])}" loading="lazy"><h3>{e(k["titre"])}</h3><p>{e(k["texte"])}</p>'
        + (f'<p class="s-credit">{e(k["credit"])}</p>' if k.get("credit") else "") + "</article>" for k in s["cartes"])
    out.append(f'<section data-cms="services" class="s-services"><div class="s-wrap"><h2>{e(s["titre"])}</h2><p class="s-intro">{e(s["intro"])}</p><div class="s-cards">{cards}</div></div></section>')
    photos = "".join(f'<img src="{img(ph["image"])}" alt="{e(ph["image_alt"])}" loading="lazy" data-pos="{q}" style="--pos:{q}">' for k, ph in enumerate(c["photos"]) for q in [k if k <= len(c["photos"]) // 2 else k - len(c["photos"])])
    out.append(f'<section data-cms="champions" class="s-texte"><div class="s-wrap s-col"><h2>{e(c["titre"])}</h2>{rich(c["texte"])}</div>'
               f'<div class="s-galerie" role="region" aria-roledescription="carrousel" aria-label="Photos du club">'
               f'<div class="s-piste">{photos}</div>'
               f'<button class="s-fl s-prec" type="button" aria-label="Photo précédente">&#8249;</button>'
               f'<button class="s-fl s-suiv" type="button" aria-label="Photo suivante">&#8250;</button>'
               f'<div class="s-points"></div></div><script src="{{{{P}}}}assets/galerie.js" defer></script></section>')
    avis = "".join(f'<blockquote><p>{e(a["texte"])}</p><cite>{e(a["auteur"])}</cite></blockquote>' for a in d["avis"])
    out.append(f'<section data-cms="avis" class="s-avis"><div class="s-wrap">{avis}</div></section>')
    ebts = "".join(btn(b, "s-btn" if k == 0 else "s-btn s-ghost") for k, b in enumerate(es.get("boutons", [])))
    out.append(f'<section data-cms="essor" class="s-duo"><div class="s-wrap"><img src="{img(es["image"])}" alt="{e(es["image_alt"])}" loading="lazy"><div><h2>{e(es["titre"])}</h2>{rich(es["texte"])}<div class="s-btns">{ebts}</div></div></div></section>')
    qs = "".join(f'<details><summary>{e(q["question"])}</summary>{rich(q["reponse"])}</details>' for q in d["faq"]["questions"])
    out.append(f'<section data-cms="faq" class="s-faq"><div class="s-wrap s-col"><h2>{e(d["faq"]["titre"])}</h2>{qs}</div></section>')
    ct = d["cta"]
    out.append(f'<section data-cms="cta" class="s-cta"><div class="s-wrap"><div><h2>{e(ct["titre"])}</h2><p>{e(ct["texte"])}</p><a class="s-btn" href="{link(ct["lien"])}"{ext(ct["lien"])}>{e(ct["bouton"])}</a></div></div></section>')
    bo = d["boutique"]
    out.append(f'<section data-cms="boutique" class="s-duo"><div class="s-wrap"><img src="{img(bo["image"])}" alt="{e(bo["image_alt"])}" loading="lazy"><div><h2>{e(bo["titre"])}</h2>{rich(bo["texte"])}<a class="s-btn" href="{link(bo["lien"])}"{ext(bo["lien"])}>{e(bo["bouton"])}</a></div></div></section>')
    out.append(f'''<section data-cms="contact" class="s-contact" id="contact">
  <div class="s-wrap s-col">
    <h2>{e(d["contact"]["titre"])}</h2>
    <form action="https://formsubmit.co/contact@chessboxingparis.com" method="POST">
      <input type="hidden" name="_subject" value="Message depuis chessboxingparis.com">
      <input type="hidden" name="_template" value="box">
      <input type="text" name="_honey" class="s-hp" tabindex="-1" autocomplete="off" aria-hidden="true">
      <label>Nom<input name="nom" required autocomplete="name"></label>
      <label>E-mail<input type="email" name="email" required autocomplete="email"></label>
      <label>Message<textarea name="message" rows="5" required></textarea></label>
      <button class="s-btn" type="submit">Envoyer</button>
    </form>
    <p class="s-alt">Ou directement : <a href="mailto:contact@chessboxingparis.com">contact@chessboxingparis.com</a></p>
  </div>
</section>''')
    return "\n\n".join(out)
