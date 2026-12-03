// Usage : node outils/lighthouse_resume.js [scores|problemes] (GitHub n'affiche que 10 notes par étape).
const mode = process.argv[2] || "tout";
// Résume les rapports Lighthouse (.lighthouseci/) : tableau dans le résumé du job + une note par page.
const fs = require("fs"), path = require("path");
const dir = ".lighthouseci";
let liens = {};
try { liens = JSON.parse(fs.readFileSync(path.join(dir, "links.json"), "utf8")); } catch (e) {}
const cats = [["performance", "Perf"], ["accessibility", "Access."], ["best-practices", "Bonnes pratiques"], ["seo", "SEO"]];
const lignes = ["| Page | " + cats.map(c => c[1]).join(" | ") + " | Rapport |", "|---" + "|---".repeat(cats.length + 1) + "|"];
const problemes = {};
for (const f of fs.readdirSync(dir).filter(f => /^lhr-.*\.json$/.test(f)).sort()) {
  const r = JSON.parse(fs.readFileSync(path.join(dir, f), "utf8"));
  const page = new URL(r.finalUrl || r.requestedUrl).pathname;
  const notes = cats.map(c => Math.round((r.categories[c[0]] || {}).score * 100));
  const lien = liens[r.requestedUrl] || "";
  lignes.push(`| ${page} | ${notes.join(" | ")} | ${lien ? `[voir](${lien})` : ""} |`);
  if (mode !== "problemes") console.log(`::notice title=Lighthouse ${page}::${cats.map((c, i) => c[1] + " " + notes[i]).join(" · ")}`);
  for (const c of cats) for (const ref of (r.categories[c[0]] || { auditRefs: [] }).auditRefs) {
    const a = r.audits[ref.id];
    const gain = ((a && a.details && a.details.overallSavingsMs) || 0);
    if (!a || a.score === null || a.score >= 0.9 || (ref.weight === 0 && gain < 300)) continue;
    const p = problemes[ref.id] || (problemes[ref.id] = { titre: a.title, cat: c[1], pages: [], poids: 0 });
    p.pages.push(page); p.poids += ref.weight * (1 - a.score) + gain / 1000;
  }
}
const top = Object.entries(problemes).sort((a, b) => b[1].poids - a[1].poids).slice(0, 10);
lignes.push("", "**Points à corriger (les plus importants d'abord)**", "");
for (const [id, p] of top) {
  lignes.push(`- ${p.titre} (${p.cat}, ${p.pages.length} page(s))`);
  if (mode !== "scores") console.log(`::notice title=A corriger ${p.cat}::${id} | ${p.titre} | ${p.pages.join(" ")}`);
}
if (process.env.GITHUB_STEP_SUMMARY && mode !== "problemes") fs.appendFileSync(process.env.GITHUB_STEP_SUMMARY, lignes.join("\n") + "\n");
console.log(lignes.join("\n"));
