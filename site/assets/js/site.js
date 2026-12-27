// Verhoven Next Gen — small site script (no frameworks needed)
(function () {
  var header = document.querySelector('.site-header');
  function onScroll() { if (header) header.classList.toggle('scrolled', window.scrollY > 20); }
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  // Mobile menu
  var menuBtn = document.querySelector('.menu-btn');
  if (menuBtn) {
    menuBtn.addEventListener('click', function () {
      var open = document.body.classList.toggle('menu-open');
      menuBtn.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
    document.querySelectorAll('.mobile-menu a').forEach(function (a) {
      a.addEventListener('click', function () {
        document.body.classList.remove('menu-open');
        menuBtn.setAttribute('aria-expanded', 'false');
      });
    });
  }

  // Fade-in on scroll
  var items = document.querySelectorAll('.reveal');
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } });
    }, { rootMargin: '0px 0px -8% 0px' });
    items.forEach(function (el) { io.observe(el); });
  } else {
    items.forEach(function (el) { el.classList.add('in'); });
  }

  // Shop photo thumbnails
  document.querySelectorAll('.product').forEach(function (p) {
    var main = p.querySelector('.main-img img');
    p.querySelectorAll('.thumbs button').forEach(function (b) {
      b.addEventListener('click', function () {
        main.src = b.querySelector('img').src;
        p.querySelectorAll('.thumbs button').forEach(function (x) { x.setAttribute('aria-pressed', 'false'); });
        b.setAttribute('aria-pressed', 'true');
      });
    });
  });

  // Training-day picker: limit days to the chosen days per week
  document.querySelectorAll('form[data-days]').forEach(function (form) {
    var perWeek = form.querySelectorAll('input[name="days_per_week"]');
    var days = form.querySelectorAll('input[name="preferred_days"]');
    var counter = form.querySelector('[data-day-count]');
    function limit() {
      var max = 1;
      perWeek.forEach(function (r) { if (r.checked) max = parseInt(r.value, 10); });
      var picked = Array.prototype.filter.call(days, function (d) { return d.checked; });
      while (picked.length > max) { picked.shift().checked = false; picked = Array.prototype.filter.call(days, function (d) { return d.checked; }); }
      if (counter) counter.textContent = '(' + picked.length + '/' + max + ')';
    }
    perWeek.forEach(function (r) { r.addEventListener('change', limit); });
    days.forEach(function (d) { d.addEventListener('change', limit); });
    limit();
  });

  // Forms: sent to Netlify Forms (works once the site is hosted on Netlify).
  document.querySelectorAll('form[data-netlify]').forEach(function (form) {
    form.addEventListener('submit', function (ev) {
      ev.preventDefault();
      if (window.SITE_PREVIEW) {
        var s = form.querySelector('.form-status');
        if (s) { s.className = 'form-status ok'; s.textContent = 'Preview only — this form starts sending once the site is live.'; }
        return;
      }
      var btn = form.querySelector('button[type="submit"]');
      var status = form.querySelector('.form-status');
      var label = btn.innerHTML;
      btn.disabled = true; btn.textContent = 'Sending…';
      var data = new FormData(form);
      var merged = {};
      data.forEach(function (v, k) { merged[k] = merged[k] ? merged[k] + ', ' + v : v; });
      var body = new URLSearchParams();
      Object.keys(merged).forEach(function (k) { body.append(k, merged[k]); });
      fetch('/', { method: 'POST', headers: { 'Content-Type': 'application/x-www-form-urlencoded' }, body: body.toString() })
        .then(function (r) {
          if (!r.ok) throw new Error(r.status);
          form.reset();
          if (status) { status.className = 'form-status ok'; status.textContent = 'Thanks — Zach will be in touch shortly.'; }
        })
        .catch(function () {
          if (status) { status.className = 'form-status err'; status.innerHTML = 'Something went wrong. Please try again or message us on Instagram.'; }
        })
        .finally(function () { btn.disabled = false; btn.innerHTML = label; });
    });
  });

  var y = document.querySelector('[data-year]');
  if (y) y.textContent = new Date().getFullYear();
})();
