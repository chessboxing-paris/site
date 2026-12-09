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
      if (!price) {
        p.innerHTML = "<b>" + esc(p.dataset.normal) + "</b><span>" + esc(mode === "normal" ? p.dataset.duree : "tarif unique") + "</span>";
      } else {
        // Compare with what it would cost without the reduction (2 full-price subscriptions for a couple).
        var full = euros(p.dataset.normal) * (mode === "couple" ? 2 : 1);
        var now = euros(price);
        var save = full && now && full > now ? full - now : 0;
        var was = full ? "<s>" + fmt(full) + (mode === "couple" ? " pour 2 abonnements" : "") + "</s>" : "";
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
