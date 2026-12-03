#!/usr/bin/env python3
"""Régénère la fin de .pages.yml (formulaires des autres pages) à partir de outils/champs/*.json.
Usage : python3 outils/pages_yml.py"""
import json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
# Même organisation que le menu du site
MENU = [("vie-du-club", "Vie du club", [("nos-salles", "Nos salles", "vie-du-club-nos-salles"),
                                        ("nos-champions", "Nos champions", "vie-du-club-nos-champions")]),
        ("competitions", "Compétitions", [("competitions-de-chessboxing", "Compétitions de chessboxing", "competitions-comp-titions-de-chessboxing"),
                                          ("regles", "Règles", "competitions-regles"),
                                          ("calendrier", "Calendrier 2026-2027", "competitions-calendrier"),
                                          ("database", "Base de données", "competitions-database"),
                                          ("wcbo-2026", "Worlds WCBO 2026", "competitions-wcbo-2026")])]
PAGES = [x for _, _, items in MENU for x in items]


def code(k):
    """Code court affiché dans Pages CMS et sur le site en mode édition : t042 -> T042, i007 -> P007 (photo)."""
    return ("P" + k[1:]) if k.startswith("i") else k.upper()


def j(x):
    return json.dumps(x, ensure_ascii=False)


def collection(name, label, path, ind, exemple):
    """Pages créées dans Pages CMS : le dossier décide de la rubrique du menu (voir build.py)."""
    return f"""{ind}- name: {name}
{ind}  label: {label}
{ind}  type: collection
{ind}  path: {path}
{ind}  subfolders: false
{ind}  format: json
{ind}  filename: "{{primary}}.json"
{ind}  create: {{ label: Ajouter une page }}
{ind}  view:
{ind}    primary: titre
{ind}    fields: [titre]
{ind}  fields:
{ind}    - {{ name: titre, label: Titre de la page, type: string, required: true, description: "Donne aussi l'adresse de la page ({exemple})." }}
{ind}    - {{ name: description, label: Résumé pour Google (1 à 2 phrases), type: text }}
{ind}    - {{ name: photo, label: Grande photo en haut (facultatif), type: image }}
{ind}    - {{ name: contenu, label: Contenu, type: rich-text, options: {{ format: html }} }}
{ind}    - {{ name: html, label: Bloc HTML (facultatif), type: code, options: {{ format: html }}, description: "Pour une page faite d'un bloc HTML complet (comme les blocs embed de Durable). S'il est rempli, il remplace la photo et le contenu ci-dessus ; le titre sert pour l'adresse et le menu." }}"""


NOUV = {"vie-du-club": ("pages-vie-du-club", "Autres pages (Vie du club)", "ex. Stage d'été -> /vie-du-club/stage-d-ete"),
        "competitions": ("pages-competitions", "Autres pages (Compétitions)", "ex. Gala de Lyon -> /competitions/gala-de-lyon")}

out = []
for gkey, glabel, items in MENU:
    out += [f"  - name: {gkey}", f"    label: {glabel}", "    type: group", "    items:"]
    for key, label, f in items:
      champs = json.loads((ROOT / "outils" / "champs" / f"{f}.json").read_text(encoding="utf-8"))
      for sec in champs:
          for c in sec["fields"]:
              c["label"] = code(c["name"]) + " · " + re.sub(r"<[^>]+>", "", c["label"])
      out.append(f"      - name: {key}\n        label: {j(label)}\n        type: file\n        path: content/pages/{f}.json\n"
                 f"        format: json\n        fields: {j(champs)}")
    n, l, ex = NOUV[gkey]
    out.append(collection(n, l, f"content/nouvelles-pages/{gkey}", "      ", ex))
out.append(collection("pages-hors-menu", "Pages hors menu", "content/nouvelles-pages", "  ", "lien direct seulement, ex. /stage-d-ete"))
out += ["  - name: gabarits", "    label: Mise en page (HTML, pour les avancés)", "    type: group", "    items:"]
for key, label, f in PAGES:
    out.append(f"      - {{ name: gabarit-{key}, label: {j(label)}, type: file, path: src/pages/{f}.html }}")
out.append("      - { name: mentions, label: Mentions légales, type: file, path: src/mentions-legales.html }")

p = ROOT / ".pages.yml"
s = p.read_text(encoding="utf-8")
s = s[:min(s.index(m) for m in ("  - name: blocs", "  - name: pages", "  - name: vie-du-club") if m in s)]
p.write_text(s + "\n".join(out) + "\n", encoding="utf-8")
print("écrit .pages.yml")
