(function () {
  var root = document.documentElement;
  var tabs = Array.prototype.slice.call(document.querySelectorAll('[role=tab]'));

  function show(id, focus) {
    tabs.forEach(function (t) {
      var on = t.getAttribute('aria-controls') === id;
      t.setAttribute('aria-selected', on);
      t.tabIndex = on ? 0 : -1;
      document.getElementById(t.getAttribute('aria-controls')).hidden = !on;
      if (on && focus) t.focus();
    });
  }
  function panelOf(el) { while (el && el.getAttribute && el.getAttribute('role') !== 'tabpanel') el = el.parentNode; return el && el.id; }
  function fromHash(scroll) {
    var el = document.getElementById(location.hash.slice(1));
    var id = el && panelOf(el);
    show(id || 'about');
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
