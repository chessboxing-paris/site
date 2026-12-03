/* Mode édition : ouvrir ?edition sur n'importe quelle page du site (et ?edition=0 ou « Quitter » pour sortir).
   Actif seulement dans l'onglet courant. Un clic sur un texte ou une photo ouvre le bon formulaire dans Pages CMS ;
   les liens et le menu fonctionnent normalement (Alt+clic sur un lien pour modifier son texte). */
(function () {
  var CMS = "https://app.pagescms.org/github/chessboxing-paris/site/main/";
  var q = location.search, on = false;
  try {
    localStorage.removeItem("cbx-edition");  // ancienne version : mode mémorisé pour toujours
    if (/[?&]edition=0/.test(q)) sessionStorage.removeItem("cbx-edition");
    else if (/[?&]edition/.test(q)) sessionStorage.setItem("cbx-edition", "1");
    on = sessionStorage.getItem("cbx-edition") === "1";
  } catch (e) { on = /[?&]edition(?!=0)/.test(q); }
  if (!on) return;

  var meta = document.querySelector('meta[name="cms"]');
  var cible = meta ? meta.getAttribute("content") : null;
  var carte = {};
  if (meta && meta.dataset.carte) {
    fetch(meta.dataset.carte).then(function (r) { return r.json(); }).then(function (d) { carte = d; }).catch(function () {});
  }

  // Repères <!--c:t001--> -> attribut data-cms sur l'élément qui contient le texte
  var w = document.createTreeWalker(document.body, NodeFilter.SHOW_COMMENT), n;
  while ((n = w.nextNode())) {
    var m = /^c:(t[0-9]+)$/.exec(n.data);
    if (m && n.parentElement && !n.parentElement.hasAttribute("data-cms")) n.parentElement.setAttribute("data-cms", m[1]);
  }

  var css = document.createElement("style");
  css.textContent =
    "[data-cms]{cursor:pointer}" +
    "img[data-cms]{pointer-events:auto}[data-cms]:hover{outline:2px dashed #F2B54F!important;outline-offset:3px}" +
    "#cbx-ed{position:fixed;left:12px;right:12px;bottom:12px;z-index:9999;background:#0b0b0c;color:#fff;border:1px solid #F2B54F;border-radius:14px;" +
    "padding:10px 14px;font:14px/1.4 Roboto,system-ui,sans-serif;display:flex;gap:12px;align-items:center;flex-wrap:wrap;box-shadow:0 6px 30px rgba(0,0,0,.4)}" +
    "#cbx-ed b{color:#F2B54F}#cbx-ed span{flex:1;min-width:200px}" +
    "#cbx-ed a{color:#0b0b0c;background:#F2B54F;border-radius:40px;padding:6px 14px;text-decoration:none;font-weight:700;white-space:nowrap}" +
    "#cbx-ed a.q{background:transparent;color:#fff;border:1px solid #555}" +
    "#cbx-tag{position:absolute;z-index:9998;background:#F2B54F;color:#0b0b0c;font:700 12px/1 Roboto,system-ui,sans-serif;padding:4px 7px;border-radius:6px;pointer-events:none;display:none}";
  document.head.appendChild(css);

  var bar = document.createElement("div");
  bar.id = "cbx-ed";
  var defaut = cible ? "<b>Mode édition</b> · cliquez sur un texte ou une photo (Alt+clic sur un lien)." : "<b>Mode édition</b> · cette page n'est pas modifiable dans Pages CMS.";
  bar.innerHTML = "<span>" + defaut + "</span>" +
    (cible ? '<a href="' + CMS + cible + '" target="pagescms" rel="noopener">Ouvrir cette page</a>' : "") +
    '<a class="q" href="?edition=0">Quitter</a>';
  document.body.appendChild(bar);
  var msg = bar.querySelector("span");

  // Étiquette avec le code du champ (T042, P007…) au survol ; le même code est écrit dans Pages CMS
  var tag = document.createElement("div");
  tag.id = "cbx-tag";
  document.body.appendChild(tag);
  function code(k) { var c = carte[k]; return c && c[2] ? c[2] : ""; }
  document.addEventListener("mouseover", function (ev) {
    var el = ev.target.closest && ev.target.closest("[data-cms]");
    var k = el && code(el.getAttribute("data-cms"));
    if (!k) { tag.style.display = "none"; return; }
    var r = el.getBoundingClientRect();
    tag.textContent = k;
    tag.style.left = (r.left + scrollX) + "px";
    tag.style.top = Math.max(0, r.top + scrollY - 22) + "px";
    tag.style.display = "block";
  });

  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }

  // Réutilise l'onglet Pages CMS : on ne le recharge que s'il montre une autre page (évite de perdre une saisie)
  // À l'ouverture, #:~:text=CODE demande au navigateur (Chrome, Edge, Safari) de défiler jusqu'au code.
  function ouvrir(k) {
    var url = CMS + cible, w = window.open("", "pagescms"), vierge = false, dernier = null;
    var frag = k ? "#:~:text=" + encodeURIComponent(k) : "";
    if (!w) { location.href = url + frag; return; }
    try { vierge = w.location.href === "about:blank"; } catch (e) { vierge = false; }
    try { dernier = sessionStorage.getItem("cbx-cms"); } catch (e) {}
    if (vierge || dernier !== url) w.location = url + frag;
    try { sessionStorage.setItem("cbx-cms", url); } catch (e) {}
    w.focus();
  }

  document.addEventListener("click", function (ev) {
    if (!cible || bar.contains(ev.target) || ev.target.closest(".s-top, .s-foot")) return;
    var lien = ev.target.closest("a[href], button, summary, input, select, textarea, label");
    if (lien && !ev.altKey) return;  // les liens et boutons gardent leur comportement normal
    var el = ev.target.closest && ev.target.closest("[data-cms]");
    if (!el && !lien && document.elementsFromPoint) {  // photo recouverte par un calque (ex. bandeau avec texte par-dessus)
      el = document.elementsFromPoint(ev.clientX, ev.clientY).filter(function (x) { return x.tagName === "IMG" && x.hasAttribute("data-cms"); })[0];
    }
    if (!el) return;
    ev.preventDefault();
    ev.stopPropagation();
    var c = carte[el.getAttribute("data-cms")], k = code(el.getAttribute("data-cms"));
    if (k && navigator.clipboard) navigator.clipboard.writeText(k).catch(function () {});
    msg.innerHTML = !c ? defaut : k
      ? "Code <b>" + esc(k) + "</b> copié · section <b>" + esc(c[0]) + "</b>. Dans Pages CMS : Ctrl+F (⌘F sur Mac) puis coller."
      : "Dans Pages CMS, ouvrez <b>" + esc(c[0]) + "</b>.";
    ouvrir(k);
  }, true);
})();
