#!/usr/bin/env python3
"""Outil ponctuel : transforme un bloc HTML (src/embeds/X.html) en
   - un modèle src/pages/X.html où chaque texte est remplacé par {{T:tNNN}}
   - un fichier content/pages/X.json avec les textes (modifiables dans Pages CMS)
   - la liste des champs pour .pages.yml (outils/champs/X.json, puis python3 outils/pages_yml.py)
Usage : python3 outils/extraire.py X"""
import html, json, re, sys, pathlib
from html.parser import HTMLParser

ROOT = pathlib.Path(__file__).resolve().parent.parent
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr", "param"}
INLINE = {"a", "abbr", "b", "bdi", "bdo", "br", "cite", "code", "data", "dfn", "em", "i", "kbd", "mark", "q", "s", "samp",
          "small", "span", "strong", "sub", "sup", "time", "u", "var", "wbr", "del", "ins"}
SKIP = {"script", "style", "svg", "noscript", "template", "iframe", "select", "textarea", "head", "title"}
KIND = {"h1": "Titre", "h2": "Titre", "h3": "Titre", "h4": "Sous-titre", "h5": "Sous-titre", "h6": "Sous-titre",
        "p": "Texte", "li": "Point", "a": "Lien", "button": "Bouton", "figcaption": "Légende", "td": "Tableau",
        "th": "Tableau", "summary": "Question", "blockquote": "Citation", "label": "Libellé", "dt": "Terme", "dd": "Définition"}


class Node:
    def __init__(self, tag, start, inner_start, parent):
        self.tag, self.start, self.inner_start, self.parent = tag, start, inner_start, parent
        self.inner_end = None
        self.children = []


class P(HTMLParser):
    def __init__(self, src):
        super().__init__(convert_charrefs=False)
        self.src = src
        self.lines = [0]
        for m in re.finditer("\n", src):
            self.lines.append(m.end())
        self.root = Node("#root", 0, 0, None)
        self.stack = [self.root]

    def off(self):
        l, c = self.getpos()
        return self.lines[l - 1] + c

    def handle_starttag(self, tag, attrs):
        start = self.off()
        end = start + len(self.get_starttag_text())
        n = Node(tag, start, end, self.stack[-1])
        self.stack[-1].children.append(n)
        if tag in VOID:
            n.inner_end = end
        else:
            self.stack.append(n)

    def handle_startendtag(self, tag, attrs):
        start = self.off()
        end = start + len(self.get_starttag_text())
        n = Node(tag, start, end, self.stack[-1])
        n.inner_end = end
        self.stack[-1].children.append(n)

    def handle_endtag(self, tag):
        pos = self.off()
        for k in range(len(self.stack) - 1, 0, -1):
            if self.stack[k].tag == tag:
                for n in self.stack[k:]:
                    n.inner_end = pos if n is self.stack[k] else None
                del self.stack[k:]
                return


def visible(s):
    t = re.sub(r"<[^>]+>", "", s)
    t = html.unescape(t).strip()
    return bool(re.search(r"[A-Za-zÀ-ÿ0-9]", t))


def inline_only(n):
    for c in n.children:
        if c.tag in SKIP or c.tag not in INLINE or c.inner_end is None or not inline_only(c):
            return False
    return True


def own_text(n, s):
    """Texte posé directement dans l'élément (hors balises enfants)."""
    pos, buf = n.inner_start, []
    for c in n.children:
        buf.append(s[pos:c.start])
        pos = c.inner_end + (len(f"</{c.tag}>") if c.tag not in VOID else 0)
    buf.append(s[pos:n.inner_end])
    return visible("".join(buf))


def decode(s):
    """Rend les entités lisibles (&eacute; -> é) sauf celles qui protègent le HTML."""
    def rep(m):
        if m.group(1) in ("amp", "lt", "gt", "#60", "#62", "#38"):
            return m.group(0)
        return html.unescape(m.group(0))
    return re.sub(r"&(#?\w+);", rep, s)


def main(name):
    src_path = ROOT / "src" / "embeds" / f"{name}.html"
    s = src_path.read_text(encoding="utf-8")
    p = P(s)
    p.feed(s)
    picks = []

    def walk(n):
        for c in n.children:
            if c.tag in SKIP or c.inner_end is None:
                continue
            inner = s[c.inner_start:c.inner_end]
            if inline_only(c) and visible(inner) and (own_text(c, s) or len(c.children) <= 1):
                picks.append(c)
            else:
                walk(c)
    walk(p.root)

    def section_of(n):
        top, cur = None, n
        while cur.parent is not None and cur.parent.tag != "#root":
            if cur.tag == "section":
                top = cur
            cur = cur.parent
        return top or cur

    out, last, texts, fields = [], 0, {}, []
    groups = {}
    for i, n in enumerate(picks, 1):
        key = f"t{i:03d}"
        inner = s[n.inner_start:n.inner_end]
        lead = re.match(r"\s*", inner).group(0)
        trail = re.search(r"\s*$", inner).group(0)
        core = inner[len(lead):len(inner) - len(trail)] if trail else inner[len(lead):]
        value = decode(core)
        texts[key] = value
        preview = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", value))).strip()
        if len(preview) > 48:
            preview = preview[:46].rstrip() + "…"
        kind = KIND.get(n.tag, "Texte")
        multi = len(value) > 90 or "<" in value
        sec = section_of(n)
        g = groups.get(id(sec))
        if g is None:
            g = groups[id(sec)] = {"name": f"s{len(groups) + 1:02d}", "label": None, "type": "object", "fields": [], "keys": []}
            fields.append(g)
        if g["label"] is None and n.tag in ("h1", "h2", "h3"):
            g["label"] = preview
        g["fields"].append({"name": key, "label": f"{kind} · {preview}", "type": "text" if multi else "string"})
        g["keys"].append(key)
        out.append(s[last:n.inner_start] + lead + "{{T:" + key + "}}" + trail)
        last = n.inner_end
    out.append(s[last:])
    nested = {}
    for k, g in enumerate(fields, 1):
        g["label"] = f"{k}. " + (g["label"] or "Section")
        nested[g["name"]] = {key: texts[key] for key in g.pop("keys")}
    texts = nested
    (ROOT / "src" / "pages").mkdir(parents=True, exist_ok=True)
    (ROOT / "content" / "pages").mkdir(parents=True, exist_ok=True)
    (ROOT / "src" / "pages" / f"{name}.html").write_text("".join(out), encoding="utf-8")
    (ROOT / "content" / "pages" / f"{name}.json").write_text(json.dumps(texts, ensure_ascii=False, indent=1), encoding="utf-8")
    (ROOT / "outils" / "champs").mkdir(exist_ok=True)
    (ROOT / "outils" / "champs" / f"{name}.json").write_text(json.dumps(fields, ensure_ascii=False), encoding="utf-8")
    print(name, sum(len(v) for v in texts.values()), "textes,", len(texts), "sections")


if __name__ == "__main__":
    for n in sys.argv[1:]:
        main(n)
