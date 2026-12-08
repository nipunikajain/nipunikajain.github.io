// Small progressive enhancements. The site works without this file.
(function () {
  var root = document.documentElement;

  // Theme toggle: follows the system until the visitor picks one.
  var btn = document.getElementById('theme');
  if (btn) btn.addEventListener('click', function () {
    var cur = root.getAttribute('data-theme') ||
      (window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light');
    var next = cur === 'dark' ? 'light' : 'dark';
    root.setAttribute('data-theme', next);
    try { localStorage.setItem('theme', next); } catch (e) {}
  });

  var article = document.getElementById('article');
  if (!article) return;

  // Wide tables scroll inside their own box instead of the page.
  article.querySelectorAll('table').forEach(function (t) {
    if (t.parentElement.classList.contains('table-wrap')) return;
    var w = document.createElement('div');
    w.className = 'table-wrap'; w.tabIndex = 0;
    w.setAttribute('role', 'region'); w.setAttribute('aria-label', 'Table');
    t.parentNode.insertBefore(w, t); w.appendChild(t);
  });

  // Heading anchors and the "On this page" list.
  var toc = document.getElementById('toc');
  var heads = article.querySelectorAll('h2[id], h3[id]');
  heads.forEach(function (h) {
    var a = document.createElement('a');
    a.className = 'anchor'; a.href = '#' + h.id; a.textContent = '#';
    a.setAttribute('aria-label', 'Link to this section');
    h.appendChild(a);
    if (toc) {
      var l = document.createElement('a');
      l.href = '#' + h.id; l.textContent = h.firstChild.textContent;
      if (h.tagName === 'H3') l.className = 'h3';
      toc.appendChild(l);
    }
  });
  if (toc && heads.length > 2) toc.hidden = false;

  // Copy the article link.
  document.querySelectorAll('.share').forEach(function (b) {
    b.addEventListener('click', function () {
      var url = b.getAttribute('data-url') || location.href;
      if (navigator.clipboard) navigator.clipboard.writeText(url).then(function () {
        var old = b.textContent; b.textContent = 'Link copied';
        setTimeout(function () { b.textContent = old; }, 1600);
      });
    });
  });
})();
