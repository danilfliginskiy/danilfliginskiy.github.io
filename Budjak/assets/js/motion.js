(() => {
  const d = document, $ = (s, r = d) => r.querySelector(s), $$ = (s, r = d) => [...r.querySelectorAll(s)];
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  const fine = matchMedia('(hover:hover) and (pointer:fine)').matches;

  /* 1. scroll progress + header hide + hero parallax, one rAF loop */
  const bar = d.createElement('div'); bar.className = 'progress'; bar.setAttribute('aria-hidden', 'true'); d.body.append(bar);
  const header = $('.header'), heroImg = $('.hero__img'), nav = $('.nav');
  let last = scrollY, tick = false;
  const frame = () => {
    tick = false;
    const y = scrollY, max = d.documentElement.scrollHeight - innerHeight;
    bar.style.setProperty('--p', max > 0 ? (y / max).toFixed(4) : 0);
    if (header && !nav?.classList.contains('is-open')) header.classList.toggle('is-hidden', y > 260 && y > last + 2 ? true : (y < last - 2 || y < 260) ? false : header.classList.contains('is-hidden'));
    if (heroImg && y < innerHeight * 1.2) heroImg.style.setProperty('--py', (y * .18).toFixed(1) + 'px');
    last = y;
  };
  addEventListener('scroll', () => { if (!tick) { tick = true; requestAnimationFrame(frame); } }, { passive: true });
  frame();

  /* 2. hero heading, word by word */
  const h1 = $('.hero h1');
  if (h1) {
    let n = 0;
    const split = node => {
      [...node.childNodes].forEach(c => {
        if (c.nodeType === 3) {
          const f = d.createDocumentFragment();
          c.textContent.split(/(\s+)/).forEach(t => {
            if (!t) return;
            if (/^\s+$/.test(t)) { f.append(' '); return; }
            const o = d.createElement('span'); o.className = 'sw';
            const i = d.createElement('span'); i.style.setProperty('--w', n++); i.textContent = t; o.append(i); f.append(o);
          });
          c.replaceWith(f);
        } else if (c.nodeType === 1 && c.tagName !== 'BR') split(c);
      });
    };
    const label = h1.textContent;
    h1.removeAttribute('data-enter'); h1.setAttribute('aria-label', label);
    split(h1); $$('.sw', h1).forEach(s => s.setAttribute('aria-hidden', 'true'));
  }

  /* 3. staggered reveal for what sits below the first screen */
  const sel = '.card, .tile, .strip li, .statement__facts > div, .cols article, .rules li, .amen li, .wall button, .section__head > p, .split__text > p, .split__text > .btn, .contact-list > div, .ptable tr, .footer__grid > div, .trio .tile';
  const rio = new IntersectionObserver(es => es.forEach(e => {
    if (!e.isIntersecting) return;
    const el = e.target; rio.unobserve(el); el.classList.add('in');
    setTimeout(() => el.classList.remove('rev', 'in'), 1900 + (+el.style.getPropertyValue('--d') || 0) * 90);
  }), { threshold: .12, rootMargin: '0px 0px -6% 0px' });
  const groups = new Map();
  $$(sel).forEach(el => {
    if (el.getBoundingClientRect().top < innerHeight * .92 || el.closest('.hero, .lb')) return;
    const k = el.parentElement; const i = groups.get(k) || 0; groups.set(k, i + 1);
    el.style.setProperty('--d', Math.min(i, 6)); el.classList.add('rev'); rio.observe(el);
  });

  /* 4. nav pill: highlight glides to the hovered link */
  const pill = $('.nav__pill');
  if (pill && fine) $$('a', pill).forEach(a => a.addEventListener('pointerenter', () => {
    pill.style.setProperty('--x', a.offsetLeft + 'px'); pill.style.setProperty('--w', a.offsetWidth + 'px');
  }));

  /* 5. magnetic buttons */
  if (fine) $$('.btn').forEach(b => {
    b.addEventListener('pointermove', e => {
      const r = b.getBoundingClientRect();
      b.style.setProperty('--mx', ((e.clientX - r.left - r.width / 2) * .12).toFixed(1) + 'px');
      b.style.setProperty('--my', ((e.clientY - r.top - r.height / 2) * .22).toFixed(1) + 'px');
    });
    b.addEventListener('pointerleave', () => { b.style.removeProperty('--mx'); b.style.removeProperty('--my'); });
  });
})();
