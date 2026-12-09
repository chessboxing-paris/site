// Galerie de l'accueil : photo au centre, voisines de chaque côté.
// Défile seule toutes les 5 s (sauf si la personne préfère moins d'animations), en pause au survol ou au clavier.
(function () {
  document.querySelectorAll('.s-galerie').forEach(function (g) {
    var imgs = [].slice.call(g.querySelectorAll('.s-piste img'));
    var n = imgs.length, cur = 0, timer = null;
    if (!n) return;
    var calme = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
    var points = g.querySelector('.s-points');
    var dots = imgs.map(function (im, i) {
      var b = document.createElement('button');
      b.type = 'button';
      b.setAttribute('aria-label', 'Photo ' + (i + 1) + ' sur ' + n);
      b.addEventListener('click', function () { aller(i); relancer(); });
      points.appendChild(b);
      return b;
    });
    function aller(i) {
      cur = (i + n) % n;
      imgs.forEach(function (im, k) {
        var pos = ((k - cur) % n + n) % n;
        if (pos > n / 2) pos -= n;
        im.dataset.pos = pos;
        im.style.setProperty('--pos', pos);
        if (Math.abs(pos) <= 2) im.loading = 'eager';
        im.setAttribute('aria-hidden', pos === 0 ? 'false' : 'true');
      });
      dots.forEach(function (d, k) { if (k === cur) d.setAttribute('aria-current', 'true'); else d.removeAttribute('aria-current'); });
    }
    function arreter() { clearInterval(timer); timer = null; }
    function relancer() { arreter(); if (!calme) timer = setInterval(function () { aller(cur + 1); }, 5000); }
    g.querySelector('.s-prec').addEventListener('click', function () { aller(cur - 1); relancer(); });
    g.querySelector('.s-suiv').addEventListener('click', function () { aller(cur + 1); relancer(); });
    imgs.forEach(function (im) {
      im.addEventListener('click', function () { var p = +im.dataset.pos; if (p) { aller(cur + p); relancer(); } });
    });
    g.addEventListener('mouseenter', arreter);
    g.addEventListener('mouseleave', relancer);
    g.addEventListener('focusin', arreter);
    g.addEventListener('focusout', relancer);
    g.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowLeft') aller(cur - 1);
      if (e.key === 'ArrowRight') aller(cur + 1);
    });
    var x0 = null;
    g.addEventListener('touchstart', function (e) { x0 = e.touches[0].clientX; arreter(); }, { passive: true });
    g.addEventListener('touchend', function (e) {
      if (x0 === null) return;
      var dx = e.changedTouches[0].clientX - x0; x0 = null;
      if (Math.abs(dx) > 40) aller(cur + (dx < 0 ? 1 : -1));
      relancer();
    });
    aller(0);
    relancer();
  });
})();
