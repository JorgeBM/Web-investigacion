(() => {
  const root = document.documentElement;
  root.classList.add('js');

  // Tema claro/oscuro
  const oscuroSistema = () => matchMedia('(prefers-color-scheme: dark)').matches;
  document.querySelector('.tema')?.addEventListener('click', () => {
    const actual = root.dataset.tema || (oscuroSistema() ? 'oscuro' : 'claro');
    const nuevo = actual === 'oscuro' ? 'claro' : 'oscuro';
    root.dataset.tema = nuevo;
    localStorage.setItem('tema', nuevo);
  });

  // Aparición al hacer scroll
  const io = new IntersectionObserver((entradas) => {
    entradas.forEach((en) => {
      if (en.isIntersecting) { en.target.classList.add('visible'); io.unobserve(en.target); }
    });
  }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
  document.querySelectorAll('.reveal').forEach((el, i) => {
    el.style.transitionDelay = `${Math.min((i % 4) * 70, 210)}ms`;
    io.observe(el);
  });

  // Barra de progreso, borde de la barra superior y sección activa
  const barra = document.querySelector('.progreso');
  const topbar = document.querySelector('.topbar');
  const enlaces = [...document.querySelectorAll('.menu a')];
  const secciones = enlaces.map((a) => document.querySelector(a.getAttribute('href')));
  const alHacerScroll = () => {
    const h = document.documentElement;
    const p = h.scrollTop / (h.scrollHeight - h.clientHeight || 1);
    barra.style.setProperty('--p', p.toFixed(4));
    topbar.classList.toggle('con-borde', h.scrollTop > 8);
    let activa = -1;
    secciones.forEach((s, i) => { if (s && s.getBoundingClientRect().top < innerHeight * 0.35) activa = i; });
    enlaces.forEach((a, i) => a.classList.toggle('activo', i === activa));
  };
  addEventListener('scroll', alHacerScroll, { passive: true });
  alHacerScroll();

  // Filtro de publicaciones
  const botones = document.querySelectorAll('.filtro');
  botones.forEach((b) => b.addEventListener('click', () => {
    botones.forEach((x) => { x.classList.toggle('activo', x === b); x.setAttribute('aria-pressed', x === b); });
    const solo = b.dataset.f === 'destacadas';
    document.querySelectorAll('.pub').forEach((p) => p.classList.toggle('oculta', solo && !p.dataset.destacada));
    document.querySelectorAll('.anio-grupo').forEach((g) => {
      g.classList.toggle('vacio', !g.querySelector('.pub:not(.oculta)'));
      g.classList.add('visible');
    });
  }));
})();
