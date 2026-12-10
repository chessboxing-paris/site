// Formula price switch: normal / reduced / couple. Without JavaScript the normal prices stay visible.
(function () {
  var box = document.querySelector(".s-tarif-choix");
  if (!box) return;
  var cards = document.querySelectorAll(".s-prix .s-p");
  var links = document.querySelectorAll(".s-prix article a.s-btn");
  box.hidden = false;
  function euros(t) { var n = parseFloat(String(t || "").replace(/\s/g, "").replace(",", ".")); return isNaN(n) ? 0 : n; }
  function fmt(n) { return n.toLocaleString("fr-FR", { maximumFractionDigits: 2 }) + " €"; }
  function esc(t) { var d = document.createElement("div"); d.textContent = t; return d.innerHTML; }
  function show(mode) {
    box.querySelectorAll("button").forEach(function (b) { b.setAttribute("aria-pressed", String(b.dataset.tarif === mode)); });
    cards.forEach(function (p) {
      var price = mode === "normal" ? null : p.dataset[mode];
      var two = mode === "couple" ? 2 : 1;
      // Struck-through steps before the price paid: full-season price (data-plein), then mid-season price, then reduced/couple.
      var steps = [];
      if (p.dataset.plein && (price || mode === "normal")) steps.push(euros(p.dataset.plein) * two);
      if (!price) {
        if (mode !== "normal") steps = [];
        var now0 = euros(p.dataset.normal);
        var save0 = steps.length && steps[0] > now0 ? steps[0] - now0 : 0;
        p.innerHTML = steps.map(function (s) { return "<s>" + fmt(s) + "</s>"; }).join("") + "<b>" + esc(p.dataset.normal) + "</b>"
          + (save0 ? '<em class="s-eco">−' + fmt(save0) + "</em>" : "") + "<span>" + esc(mode === "normal" ? p.dataset.duree : "tarif unique") + "</span>";
      } else {
        // Compare with what it would cost without any reduction (2 full-price subscriptions for a couple).
        steps.push(euros(p.dataset.normal) * two);
        var now = euros(price);
        var save = steps[0] && now && steps[0] > now ? steps[0] - now : 0;
        var was = steps.map(function (s, i) { return "<s>" + fmt(s) + (two === 2 && i === 0 ? " pour 2 abonnements" : "") + "</s>"; }).join("");
        var badge = save ? '<em class="s-eco">−' + fmt(save) + "</em>" : "";
        var sub = mode === "couple" ? "pour vous deux · " + p.dataset.duree : p.dataset.duree;
        p.innerHTML = was + "<b>" + esc(price) + "</b>" + badge + "<span>" + esc(sub) + "</span>";
      }
    });
    links.forEach(function (a) {
      try {
        var u = new URL(a.href);
        if (!/espace\.chessboxingparis\.com$/.test(u.hostname)) return;
        var card = a.closest("article").querySelector(".s-p");
        if (mode !== "normal" && card.dataset[mode]) u.searchParams.set("tarif", mode); else u.searchParams.delete("tarif");
        a.href = u.toString();
      } catch (e) {}
    });
  }
  box.addEventListener("click", function (e) {
    var b = e.target.closest("button[data-tarif]");
    if (b) show(b.dataset.tarif);
  });
})();
