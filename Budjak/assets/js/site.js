(() => {
  const d = document, $ = (s, r = d) => r.querySelector(s), $$ = (s, r = d) => [...r.querySelectorAll(s)];
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* header: solid after scroll, mobile menu */
  const header = $('.header');
  if (header) {
    const solid = () => header.classList.toggle('is-solid', scrollY > 24 || header.dataset.solid === '1');
    solid(); addEventListener('scroll', solid, { passive: true });
    const burger = $('.burger'), nav = $('.nav');
    burger?.addEventListener('click', () => {
      const open = burger.getAttribute('aria-expanded') !== 'true';
      burger.setAttribute('aria-expanded', open);
      burger.setAttribute('aria-label', open ? 'Закрыть меню' : 'Открыть меню');
      nav.classList.toggle('is-open', open);
      d.body.style.overflow = open ? 'hidden' : '';
    });
    addEventListener('keydown', e => { if (e.key === 'Escape' && nav?.classList.contains('is-open')) burger.click(); });
  }

  /* reveals: section headings and the one dealt photo per page */
  const io = new IntersectionObserver(es => es.forEach(e => {
    if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); }
  }), { threshold: .2, rootMargin: '0px 0px -8% 0px' });
  $$('.rv, .clip').forEach(el => io.observe(el));

  /* word highlight moment */
  const st = $('.statement');
  if (st) {
    const p = $('.big', st);
    if (reduce) st.classList.add('static');
    else {
      p.innerHTML = p.textContent.trim().split(/\s+/).map(w => `<span class="w">${w}</span>`).join(' ');
      const ws = $$('.w', p);
      const upd = () => {
        const r = p.getBoundingClientRect(), h = innerHeight;
        const k = Math.min(1, Math.max(0, (h * .85 - r.top) / (h * .55 + r.height * .6)));
        const n = Math.round(k * ws.length);
        ws.forEach((w, i) => w.classList.toggle('on', i < n));
      };
      upd(); addEventListener('scroll', upd, { passive: true }); addEventListener('resize', upd);
    }
  }

  /* room gallery */
  const g = $('[data-gallery]');
  if (g) {
    const main = $('.gallery__main img', g), btns = $$('.thumbs button', g);
    let i = 0;
    const go = n => {
      i = (n + btns.length) % btns.length;
      const src = btns[i].dataset.full, alt = btns[i].dataset.alt;
      main.classList.add('out');
      setTimeout(() => { main.src = src; main.alt = alt; main.onload = () => main.classList.remove('out'); }, 180);
      btns.forEach((b, k) => b.setAttribute('aria-current', k === i));
    };
    btns.forEach((b, k) => b.addEventListener('click', () => go(k)));
    $('[data-prev]', g)?.addEventListener('click', e => { e.stopPropagation(); go(i - 1); });
    $('[data-next]', g)?.addEventListener('click', e => { e.stopPropagation(); go(i + 1); });
    $('.gallery__main', g).addEventListener('click', () => openLB(btns.map(b => b.dataset.full), i));
  }

  /* lightbox */
  let lb, list = [], cur = 0;
  function openLB(srcs, at) {
    list = srcs; cur = at;
    if (!lb) {
      lb = d.createElement('div'); lb.className = 'lb'; lb.setAttribute('role', 'dialog'); lb.setAttribute('aria-modal', 'true'); lb.setAttribute('aria-label', 'Просмотр фотографии');
      lb.innerHTML = '<img alt=""><button class="x" aria-label="Закрыть">✕</button><button class="p" aria-label="Предыдущее фото">←</button><button class="n" aria-label="Следующее фото">→</button>';
      d.body.append(lb);
      lb.addEventListener('click', e => { if (e.target === lb || e.target.classList.contains('x')) closeLB(); });
      $('.p', lb).onclick = () => show(cur - 1); $('.n', lb).onclick = () => show(cur + 1);
      addEventListener('keydown', e => {
        if (!lb.classList.contains('is-open')) return;
        if (e.key === 'Escape') closeLB(); if (e.key === 'ArrowLeft') show(cur - 1); if (e.key === 'ArrowRight') show(cur + 1);
      });
    }
    show(at); lb.classList.add('is-open'); d.body.style.overflow = 'hidden'; $('.x', lb).focus();
  }
  function show(n) { cur = (n + list.length) % list.length; $('img', lb).src = list[cur]; }
  function closeLB() { lb.classList.remove('is-open'); d.body.style.overflow = ''; }
  const wall = $$('.wall button');
  wall.forEach((b, k) => b.addEventListener('click', () => openLB(wall.map(x => x.dataset.full), k)));

  /* booking request: opens the mail client with the form filled in */
  $$('form[data-book]').forEach(f => f.addEventListener('submit', e => {
    e.preventDefault();
    const v = n => f.elements[n]?.value?.trim() || '—';
    const body = `Здравствуйте! Хочу забронировать номер.%0A%0AНомер: ${encodeURIComponent(f.dataset.room || v('room'))}%0AЗаезд: ${encodeURIComponent(v('from'))}%0AВыезд: ${encodeURIComponent(v('to'))}%0AГостей: ${encodeURIComponent(v('guests'))}%0AИмя: ${encodeURIComponent(v('name'))}%0AТелефон: ${encodeURIComponent(v('phone'))}%0AКомментарий: ${encodeURIComponent(v('msg'))}`;
    location.href = `mailto:gdbudgak@gmail.com?subject=${encodeURIComponent('Бронирование — гостевой дом «Буджак»')}&body=${body}`;
    const note = $('.form-note', f); if (note) note.textContent = 'Открылось письмо с вашей заявкой — отправьте его, и мы ответим. Или позвоните: +7 926 900-92-85.';
  }));
  /* min dates, and the hero search: check-out follows check-in */
  const today = new Date().toISOString().slice(0, 10);
  $$('input[type=date]').forEach(i => i.min = today);
  $$('input[name=from]').forEach(f => f.addEventListener('change', () => {
    const t = f.form.elements.to; if (!t) return;
    t.min = f.value || today; if (t.value && t.value < t.min) t.value = '';
  }));
  /* prefill the booking form from ?from=&to=&guests= */
  const q = new URLSearchParams(location.search), bf = $('form[data-book]#book, #book form[data-book]');
  if (bf) ['from', 'to', 'guests'].forEach(k => { if (q.get(k) && bf.elements[k]) bf.elements[k].value = q.get(k); });
})();
