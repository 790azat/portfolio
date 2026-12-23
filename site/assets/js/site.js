(function () {
  var lb = document.getElementById('lb'), img = lb.querySelector('img'), cap = lb.querySelector('figcaption');
  var list = [], idx = 0, opener = null;
  function show(i) {
    idx = (i + list.length) % list.length;
    img.src = list[idx].dataset.full; img.alt = list[idx].dataset.cap; cap.textContent = list[idx].dataset.cap;
  }
  document.querySelectorAll('[data-g]').forEach(function (g) {
    var btns = Array.prototype.slice.call(g.querySelectorAll('button'));
    btns.forEach(function (b, i) {
      b.addEventListener('click', function () { list = btns; show(i); opener = b; lb.classList.add('open'); document.body.style.overflow = 'hidden'; lb.querySelector('.x').focus(); });
    });
  });
  function close() { lb.classList.remove('open'); document.body.style.overflow = ''; if (opener) opener.focus(); }
  lb.querySelector('.x').onclick = close;
  lb.querySelector('.pv').onclick = function (e) { e.stopPropagation(); show(idx - 1); };
  lb.querySelector('.nx').onclick = function (e) { e.stopPropagation(); show(idx + 1); };
  lb.addEventListener('click', function (e) { if (e.target === lb) close(); });
  document.addEventListener('keydown', function (e) {
    if (!lb.classList.contains('open')) return;
    if (e.key === 'Escape') close();
    if (e.key === 'ArrowLeft') show(idx - 1);
    if (e.key === 'ArrowRight') show(idx + 1);
    // Tab ходит только по кнопкам просмотра
    if (e.key === 'Tab') {
      var bs = Array.prototype.slice.call(lb.querySelectorAll('button')), at = bs.indexOf(document.activeElement);
      e.preventDefault(); bs[(at + (e.shiftKey ? -1 : 1) + bs.length) % bs.length].focus();
    }
  });
  // Цели Метрики: клик по способу связи (telegram, whatsapp, viber, phone, email)
  const goals = [['t.me/', 'telegram'], ['wa.me/', 'whatsapp'], ['viber:', 'viber'], ['tel:', 'phone'], ['mailto:', 'email']];
  document.addEventListener('click', e => {
    const a = e.target.closest('a[href]');
    if (!a || typeof window.ym !== 'function') return;
    const g = goals.find(([part]) => a.getAttribute('href').includes(part));
    // место на странице и язык: видно, какой блок приводит клиентов
    var box = a.closest('section[id],header,footer');
    if (g) window.ym(113109354, 'reachGoal', g[1], { place: box ? box.id || box.className.split(' ')[0] : a.className || 'page', page: location.pathname });
  });
  // Запоминаем выбранный язык: с главной армянской страницы человек потом сразу попадает на свой язык
  document.querySelectorAll('.lang a').forEach(function (a) {
    a.addEventListener('click', function () { try { localStorage.setItem('lang', a.dataset.lang); } catch (e) {} });
  });
  document.getElementById('y').textContent = new Date().getFullYear();
})();
// Меню на телефоне закрывается после выбора и по клику мимо
(function () {
  var m = document.querySelector('.menu');
  if (m) document.addEventListener('click', function (e) { if (!m.contains(e.target) || e.target.closest('.menu a')) m.open = false; });
})();
// Главное видео: грузится только по нажатию
(function () {
  var f = document.querySelector('.vid__frame');
  if (!f) return;
  var v = f.querySelector('video'), b = f.querySelector('.vid__play');
  b.addEventListener('click', function () {
    b.hidden = true; b.style.display = 'none'; v.controls = true; v.play(); v.focus();
    if (window.ym) window.ym(113109354, 'reachGoal', 'video', { page: location.pathname });
  });
})();
// Форма заявки: уходит Азату в Telegram через бота на Cloudflare (bot/worker.js, /lead)
(function () {
  var form = document.getElementById('lead');
  if (!form) return;
  var msg = form.querySelector('.req__msg'), btn = form.querySelector('button'), e = form.elements;
  // ошибка стоит под своим полем и пропадает, как только поле исправлено
  function bad(el, on) {
    if (on) el.setAttribute('aria-invalid', 'true'); else el.removeAttribute('aria-invalid');
    document.getElementById(el.getAttribute('aria-describedby')).textContent = on ? el.dataset.bad : '';
    return on;
  }
  function noName() { return !e.name.value.trim(); }
  function noPhone() { var d = e.phone.value.replace(/\D/g, '').length; return d < 8 || d > 15; }
  [[e.name, noName], [e.phone, noPhone]].forEach(function (f) {
    f[0].addEventListener('input', function () { if (f[0].hasAttribute('aria-invalid')) bad(f[0], f[1]()); });
    f[0].addEventListener('blur', function () { if (f[0].value.trim()) bad(f[0], f[1]()); });
  });
  form.addEventListener('submit', function (ev) {
    ev.preventDefault();
    var n = bad(e.name, noName()), p = bad(e.phone, noPhone());
    if (n || p) { msg.textContent = ''; (n ? e.name : e.phone).focus(); return; }
    msg.textContent = ''; btn.disabled = true;
    var stop = window.AbortController ? new AbortController() : null;
    var timer = setTimeout(function () { if (stop) stop.abort(); }, 15000);
    fetch('https://evnweb-bot.vip-azatazat.workers.dev/lead', {
      method: 'POST', headers: { 'Content-Type': 'application/json' }, signal: stop ? stop.signal : undefined,
      body: JSON.stringify({ name: e.name.value.trim(), phone: e.phone.value.trim(), type: e.type.value, website: e.website.value,
        lang: document.documentElement.lang, page: location.pathname, from: document.referrer })
    }).then(function (r) { if (!r.ok) throw r.status; return r.json(); }).then(function () {
      form.querySelector('.req__in').hidden = true;
      var ok = form.querySelector('.req__ok'); ok.hidden = false; ok.focus();
      if (window.ym) window.ym(113109354, 'reachGoal', 'lead', { type: e.type.value || 'none', page: location.pathname });
    }).catch(function () { msg.textContent = form.dataset.err; }).then(function () { clearTimeout(timer); btn.disabled = false; });
  });
})();
// Блоки ниже первого экрана мягко появляются при прокрутке
(function () {
  if (!('IntersectionObserver' in window) || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  var io = new IntersectionObserver(function (es) {
    es.forEach(function (x) { if (x.isIntersecting) { x.target.classList.add('in'); io.unobserve(x.target); } });
  }, { rootMargin: '0px 0px -6% 0px' });
  document.querySelectorAll('.section .head, .tile, .work, .feats > *, .steps > *, .shots figure, .case, .req').forEach(function (el) {
    if (el.getBoundingClientRect().top < innerHeight) return;
    el.style.setProperty('--d', Math.min(Array.prototype.indexOf.call(el.parentNode.children, el), 3) * 50 + 'ms');
    el.classList.add('rise'); io.observe(el);
    el.addEventListener('transitionend', function done(ev) { if (ev.target === el) { el.classList.remove('rise', 'in'); el.removeEventListener('transitionend', done); } });
  });
})();
// Первый экран: три сцены сменяют друг друга; на узком экране сцена уменьшается под ширину
(function () {
  var stage = document.querySelector('.stage');
  if (!stage) return;
  var scenes = stage.querySelectorAll('.scene'), dots = stage.querySelectorAll('.scenes__dots button'), i = 0, timer;
  function fit() { stage.style.setProperty('--k', Math.min(1, stage.clientWidth / 600)); }
  function show(n) {
    i = (n + scenes.length) % scenes.length;
    scenes.forEach(function (s, k) { s.classList.toggle('on', k === i); });
    dots.forEach(function (d, k) { d.classList.toggle('on', k === i); });
  }
  function play() {
    clearInterval(timer);
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    timer = setInterval(function () { if (!document.hidden) show(i + 1); }, 5500);
  }
  dots.forEach(function (d, k) { d.addEventListener('click', function () { show(k); play(); }); });
  stage.addEventListener('mouseenter', function () { clearInterval(timer); });
  stage.addEventListener('mouseleave', play);
  window.addEventListener('resize', fit);
  fit(); play();
})();
