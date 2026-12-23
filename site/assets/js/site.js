// Карусель проектов: копия карточек в конце ленты, чтобы она крутилась бесконечно (до привязки лайтбокса — клики работают и у копий)
(function () {
  var track = document.querySelector('.projects');
  if (!track) return;
  Array.prototype.slice.call(track.children).forEach(function (c) {
    var k = c.cloneNode(true);
    k.setAttribute('aria-hidden', 'true'); k.classList.add('pj--clone');
    k.querySelectorAll('a,button').forEach(function (el) { el.setAttribute('tabindex', '-1'); });
    track.appendChild(k);
  });
})();
(function () {
  var lb = document.getElementById('lb'), img = lb.querySelector('img'), cap = lb.querySelector('figcaption');
  var list = [], idx = 0;
  function show(i) {
    idx = (i + list.length) % list.length;
    img.src = list[idx].dataset.full; img.alt = list[idx].dataset.cap; cap.textContent = list[idx].dataset.cap;
  }
  document.querySelectorAll('[data-g]').forEach(function (g) {
    var btns = Array.prototype.slice.call(g.querySelectorAll('button'));
    btns.forEach(function (b, i) {
      b.addEventListener('click', function () { list = btns; show(i); lb.classList.add('open'); document.body.style.overflow = 'hidden'; });
    });
  });
  function close() { lb.classList.remove('open'); document.body.style.overflow = ''; }
  lb.querySelector('.x').onclick = close;
  lb.querySelector('.pv').onclick = function (e) { e.stopPropagation(); show(idx - 1); };
  lb.querySelector('.nx').onclick = function (e) { e.stopPropagation(); show(idx + 1); };
  lb.addEventListener('click', function (e) { if (e.target === lb) close(); });
  document.addEventListener('keydown', function (e) {
    if (!lb.classList.contains('open')) return;
    if (e.key === 'Escape') close();
    if (e.key === 'ArrowLeft') show(idx - 1);
    if (e.key === 'ArrowRight') show(idx + 1);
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
// Карусель проектов: едет сама по кругу, стоит при наведении, касании и открытом лайтбоксе; стрелки и палец тоже листают
(function () {
  var track = document.querySelector('.projects'), lb = document.getElementById('lb');
  if (!track) return;
  var cards = track.children, n = cards.length / 2, pos = 0, last = 0, hold = 0, hover = false, SPEED = 45;
  var still = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  function half() { return cards[n].offsetLeft - cards[0].offsetLeft; }
  function step() { return cards[1].offsetLeft - cards[0].offsetLeft; }
  function wrap() {
    var h = half(), x = track.scrollLeft;
    if (x >= h) x -= h; else if (x < 1) x += h; else return;
    track.scrollLeft = x;
  }
  function pause(ms) { hold = Math.max(hold, performance.now() + ms); }
  function tick(t) {
    var dt = Math.min(64, t - (last || t)); last = t;
    if (!still && !hover && t > hold && !(lb && lb.classList.contains('open'))) {
      if (Math.abs(track.scrollLeft - pos) > 2) pos = track.scrollLeft;
      pos += SPEED * dt / 1000;
      var h = half(); if (pos >= h) pos -= h;
      track.scrollLeft = pos;
    } else pos = track.scrollLeft;
    requestAnimationFrame(tick);
  }
  track.addEventListener('mouseenter', function () { hover = true; });
  track.addEventListener('mouseleave', function () { hover = false; });
  track.addEventListener('touchstart', function () { pause(4000); }, { passive: true });
  track.addEventListener('touchend', function () { pause(2500); }, { passive: true });
  track.addEventListener('focusin', function () { pause(6000); });
  var t; track.addEventListener('scroll', function () { clearTimeout(t); t = setTimeout(function () { if (performance.now() < hold || hover) wrap(); pos = track.scrollLeft; }, 120); });
  document.querySelectorAll('.carousel-nav__btn').forEach(function (b) {
    b.addEventListener('click', function () {
      pause(3500);
      if (+b.dataset.dir < 0 && track.scrollLeft < step()) track.scrollLeft += half();
      track.scrollBy({ left: step() * +b.dataset.dir, behavior: 'smooth' });
    });
  });
  track.scrollLeft = 1; pos = 1;
  requestAnimationFrame(tick);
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
// Блок «Мобильные приложения»: телефоны уменьшаются под ширину экрана
(function () {
  var st = document.querySelector('.apps__stage');
  if (!st) return;
  function fit() { st.style.setProperty('--k', Math.min(1, st.clientWidth / 600)); }
  fit(); window.addEventListener('resize', fit);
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
  function bad(el, on) { if (on) el.setAttribute('aria-invalid', 'true'); else el.removeAttribute('aria-invalid'); return on; }
  form.addEventListener('submit', function (ev) {
    ev.preventDefault();
    var digits = e.phone.value.replace(/\D/g, '').length;
    var n = bad(e.name, !e.name.value.trim()), p = bad(e.phone, digits < 8 || digits > 15);
    if (n || p) { msg.textContent = form.dataset.bad; (n ? e.name : e.phone).focus(); return; }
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
