// Small, dependency-free enhancements. The site works without this file.
(function () {
  var root = document.documentElement;

  function read(key) { try { return localStorage.getItem(key); } catch (e) { return null; } }
  function write(key, value) { try { localStorage.setItem(key, value); } catch (e) { /* private window */ } }

  // Display preferences
  [['large-text', 'eef-large-text'], ['calm', 'eef-calm']].forEach(function (pair) {
    var cls = pair[0], key = pair[1];
    var button = document.querySelector('[data-toggle="' + cls + '"]');
    if (!button) return;
    button.setAttribute('aria-pressed', String(root.classList.contains(cls)));
    button.addEventListener('click', function () {
      var on = root.classList.toggle(cls);
      button.setAttribute('aria-pressed', String(on));
      write(key, on ? '1' : '0');
    });
  });

  // Mobile navigation
  var toggle = document.querySelector('.nav-toggle');
  var nav = document.getElementById('site-nav');
  if (toggle && nav) {
    var setOpen = function (open) {
      nav.classList.toggle('open', open);
      toggle.setAttribute('aria-expanded', String(open));
      toggle.textContent = open ? 'Close' : 'Menu';
    };
    toggle.addEventListener('click', function () { setOpen(!nav.classList.contains('open')); });
    document.addEventListener('keydown', function (event) {
      if (event.key === 'Escape' && nav.classList.contains('open')) { setOpen(false); toggle.focus(); }
    });
    nav.addEventListener('click', function (event) { if (event.target.closest('a')) setOpen(false); });
  }

  // Copy an email address
  document.querySelectorAll('[data-copy]').forEach(function (button) {
    if (!navigator.clipboard) return;
    button.hidden = false;
    var status = document.getElementById(button.getAttribute('aria-describedby'));
    button.addEventListener('click', function () {
      navigator.clipboard.writeText(button.getAttribute('data-copy')).then(function () {
        if (status) status.textContent = 'Email address copied.';
      }, function () {
        if (status) status.textContent = 'Copy did not work. Please select the address above.';
      });
    });
  });
})();
