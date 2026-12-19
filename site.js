(function () {
  var root = document.documentElement;
  var tabs = Array.prototype.slice.call(document.querySelectorAll('.tabs > [role=tab]'));

  function show(id, focus) {
    tabs.forEach(function (t) {
      var on = t.getAttribute('aria-controls') === id;
      t.setAttribute('aria-selected', on);
      t.tabIndex = on ? 0 : -1;
      document.getElementById(t.getAttribute('aria-controls')).hidden = !on;
      if (on && focus) t.focus();
    });
  }
  var subs = Array.prototype.slice.call(document.querySelectorAll('.subtabs [role=tab]'));
  function showSub(id) {
    subs.forEach(function (t) {
      var on = t.getAttribute('aria-controls') === id;
      t.setAttribute('aria-selected', on);
      document.getElementById(t.getAttribute('aria-controls')).hidden = !on;
    });
  }
  subs.forEach(function (t) {
    t.addEventListener('click', function () { showSub(t.getAttribute('aria-controls')); });
  });
  function subOf(el) { while (el && el.classList && !el.classList.contains('sub')) el = el.parentNode; return el && el.id; }
  function panelOf(el) { while (el && el.getAttribute && el.getAttribute('role') !== 'tabpanel') el = el.parentNode; return el && el.id; }
  function fromHash(scroll) {
    var el = document.getElementById(location.hash.slice(1));
    var id = el && panelOf(el);
    show(id || 'about');
    var sid = el && subOf(el);
    if (sid) showSub(sid);
    if (el && el.tagName === 'DETAILS') el.open = true;
    if (id && scroll && el.id !== id) el.scrollIntoView();
  }
  tabs.forEach(function (t, i) {
    t.addEventListener('click', function () {
      var id = t.getAttribute('aria-controls');
      show(id); history.replaceState(null, '', '#' + id);
    });
    t.addEventListener('keydown', function (e) {
      var d = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0;
      if (!d) return;
      show(tabs[(i + d + tabs.length) % tabs.length].getAttribute('aria-controls'), true);
    });
  });
  window.addEventListener('hashchange', function () { fromHash(true); });
  fromHash(true);

  /* theme toggle: follows the system until the visitor picks one */
  var btn = document.querySelector('.theme-toggle');
  function dark() {
    var t = root.getAttribute('data-theme');
    return t ? t === 'dark' : matchMedia('(prefers-color-scheme: dark)').matches;
  }
  function sync() { btn.setAttribute('aria-pressed', dark()); }
  btn.addEventListener('click', function () {
    var next = dark() ? 'light' : 'dark';
    root.setAttribute('data-theme', next);
    try { localStorage.setItem('theme', next); } catch (e) {}
    sync();
  });
  sync();

  /* world map: choose a country (on the map or in the list) to zoom in */
  var wmap = document.querySelector('.map-world');
  if (wmap) {
    var W0 = 1000, H0 = 394, VB = [0, 0, W0, H0];
    var lx = function (lon) { return (lon + 180) * W0 / 360; }, ly = function (lat) { return (84 - lat) * W0 / 360; };
    var BOX = { iran: [44, 25, 63, 40], uk: [-8.5, 49.5, 2.5, 59], usa: [-125, 24, -66, 50], canada: [-132, 41, -52, 62], tanzania: [29, -12, 41, -1],
      uae: [51, 22, 57, 26.5], italy: [6, 36, 19, 47.5], austria: [9, 46, 17.5, 49.5], germany: [5.5, 47, 15.5, 55.5],
      lebanon: [35, 33, 36.8, 34.8], syria: [35.5, 32, 42.5, 37.5], 'canada-west': [-125.5, 48, -113.5, 52], 'canada-east': [-80.5, 43.5, -72.5, 46] };
    var reset = document.querySelector('.map-reset');
    var reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
    function scale() {
      var u = VB[2] / (wmap.clientWidth || W0);
      var sh = wmap.querySelector('.wm-shadow'); if (sh) sh.setAttribute('transform', 'translate(' + 3 * u + ' ' + 2 * u + ')');
      wmap.querySelectorAll('.wm-city circle, .wm-lived circle').forEach(function (c) { c.setAttribute('r', 5 * u); c.style.strokeWidth = 1.5 * u; });
      wmap.querySelectorAll('.wm-label').forEach(function (t) {
        var c = t.previousElementSibling;
        t.setAttribute('font-size', 13 * u); t.style.strokeWidth = 4 * u;
        var side = t.parentNode.getAttribute('data-side') || 'r', cx = parseFloat(c.getAttribute('cx')), cy = parseFloat(c.getAttribute('cy'));
        t.setAttribute('text-anchor', side === 'l' ? 'end' : side === 'r' ? 'start' : 'middle');
        t.setAttribute('x', cx + (side === 'l' ? -9 : side === 'r' ? 9 : 0) * u);
        t.setAttribute('y', cy + (side === 'a' ? -9 : side === 'b' ? 19 : 4) * u);
      });
    }
    function fit(b) {
      var x0 = lx(b[0]), x1 = lx(b[2]), y0 = ly(b[3]), y1 = ly(b[1]);
      var w = (x1 - x0) * 1.2, h = (y1 - y0) * 1.2, a = W0 / H0;
      if (w / h < a) w = h * a; else h = w / a;
      return [(x0 + x1) / 2 - w / 2, (y0 + y1) / 2 - h / 2, w, h];
    }
    function go(to, done) {
      if (reduce) { VB = to.slice(); wmap.setAttribute('viewBox', VB.join(' ')); scale(); if (done) done(); return; }
      var from = VB.slice(), t0 = null;
      function step(t) {
        if (t0 === null) t0 = t;
        var p = reduce ? 1 : Math.min(1, (t - t0) / 450), e = p < 0.5 ? 2 * p * p : 1 - Math.pow(-2 * p + 2, 2) / 2;
        VB = from.map(function (v, i) { return v + (to[i] - v) * e; });
        wmap.setAttribute('viewBox', VB.join(' ')); scale();
        if (p < 1) requestAnimationFrame(step); else if (done) done();
      }
      requestAnimationFrame(step);
    }
    function zoom(k) {
      var box = k ? fit(BOX[k]) : [0, 0, W0, H0];
      wmap.querySelectorAll('.wm-city').forEach(function (g) { g.classList.toggle('on', (' ' + g.getAttribute('data-country') + ' ').indexOf(' ' + k + ' ') >= 0); });
      reset.setAttribute('aria-pressed', !k);
      document.querySelectorAll('[data-zoom]').forEach(function (e) { if (e.tagName === 'BUTTON' && e.classList.contains('place')) e.setAttribute('aria-pressed', e.getAttribute('data-zoom') === k); });
      go(box);
    }
    document.querySelectorAll('[data-zoom]').forEach(function (e) {
      e.addEventListener('click', function () { zoom(e.getAttribute('data-zoom')); wmap.scrollIntoView({ block: 'nearest', behavior: reduce ? 'auto' : 'smooth' }); });
      e.addEventListener('keydown', function (ev) { if (e.tagName !== 'BUTTON' && (ev.key === 'Enter' || ev.key === ' ')) { ev.preventDefault(); zoom(e.getAttribute('data-zoom')); } });
    });
    reset.addEventListener('click', function () { zoom(null); });
    var lv = document.querySelector('.map-lived');
    if (lv) lv.addEventListener('click', function () {
      var on = lv.getAttribute('aria-pressed') !== 'true';
      lv.setAttribute('aria-pressed', on);
      wmap.querySelectorAll('.wm-lived').forEach(function (g) { g.classList.toggle('off', !on); });
    });
    window.addEventListener('resize', scale);
    scale();
  }

  /* photo slots: photos/manifest.json lists each photo and where it goes */
  fetch('photos/manifest.json').then(function (r) { return r.ok ? r.json() : { photos: [] }; }).then(function (m) {
    (m.photos || []).forEach(function (p) {
      var box = document.querySelector('[data-photos="' + p.key + '"]');
      if (!box || !p.file) return;
      var fig = document.createElement('figure');
      var img = document.createElement('img');
      img.src = 'photos/' + p.file; img.alt = p.alt || p.caption || ''; img.loading = 'lazy';
      fig.appendChild(img);
      if (p.caption) { var c = document.createElement('figcaption'); c.textContent = p.caption; fig.appendChild(c); }
      box.appendChild(fig);
    });
  }).catch(function () {});
})();
