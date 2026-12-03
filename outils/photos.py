#!/usr/bin/env python3
"""Outil ponctuel : chaque <img> des gabarits src/pages/X.html devient un champ photo {{I:iNNN}}
rangé dans la section du texte qui le précède (content/pages/X.json + outils/champs/X.json)."""
import json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import build  # noqa: E402  (réécrit les URL en img/... locales)

for tpl in sorted((ROOT / "src" / "pages").glob("*.html")):
    name = tpl.stem
    s = build.embed(tpl.name, tpl.read_text(encoding="utf-8"))
    data = json.loads((ROOT / "content" / "pages" / f"{name}.json").read_text(encoding="utf-8"))
    champs = json.loads((ROOT / "outils" / "champs" / f"{name}.json").read_text(encoding="utf-8"))
    sec_of = {k: sec for sec, d in data.items() for k in d}
    n = 0

    def rep(m):
        global n
        pre = s[:m.start()]
        keys = re.findall(r"\{\{T:(t[0-9]+)\}\}", pre)
        sec = sec_of[keys[-1]] if keys else next(iter(data))
        n += 1
        k = f"i{n:03d}"
        data[sec][k] = m.group(2)
        alt = re.search(r'alt="([^"]*)"', m.group(0))
        lab = "Photo" + (" · " + alt.group(1)[:50] if alt and alt.group(1) else "")
        next(c for c in champs if c["name"] == sec)["fields"].append({"name": k, "label": lab, "type": "image"})
        return m.group(1) + "{{I:" + k + "}}"
    s = re.sub(r'(<img\b[^>]*?\ssrc=")\{\{P\}\}(img/[^"]+)', rep, s)
    tpl.write_text(s, encoding="utf-8")
    (ROOT / "content" / "pages" / f"{name}.json").write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (ROOT / "outils" / "champs" / f"{name}.json").write_text(json.dumps(champs, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(name, n, "photos")
