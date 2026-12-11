#!/usr/bin/env python3
"""Genera la web estática (dist/) a partir de data/cv.json.

Uso:  python3 scripts/build.py
Sin dependencias externas. Cloudflare Pages lo ejecuta en cada push.
"""
import json
import shutil
from collections import OrderedDict
from datetime import date
from html import escape as e
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = json.loads((ROOT / "data" / "cv.json").read_text(encoding="utf-8"))
OUT = ROOT / "dist"

MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]


def fecha_corta(iso):
    partes = iso.split("-")
    if len(partes) >= 2:
        return f"{MESES[int(partes[1]) - 1]} {partes[0]}"
    return iso


def iniciales(nombre):
    p = nombre.split()
    return (p[0][0] + (p[1][0] if len(p) > 1 else "")).upper()


def etiqueta(num, texto):
    return f'<p class="kicker"><span>{num:02d}</span>{e(texto)}</p>'


# Ilustración del hero: dos trayectorias que se cruzan sin chocar (robot bimanual)
HERO_SVG = """
<svg class="hero-art" viewBox="0 0 520 520" role="img" aria-label="Dos trayectorias robóticas que se cruzan sin colisionar">
  <defs>
    <linearGradient id="g1" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" style="stop-color:var(--acento)"/><stop offset="1" style="stop-color:var(--acento-2)"/>
    </linearGradient>
    <pattern id="grid" width="26" height="26" patternUnits="userSpaceOnUse">
      <path d="M26 0H0V26" fill="none" style="stroke:var(--linea)" stroke-width="1"/>
    </pattern>
  </defs>
  <circle cx="260" cy="260" r="236" fill="url(#grid)" />
  <circle cx="260" cy="260" r="236" fill="none" style="stroke:var(--linea-fuerte)" />
  <circle cx="260" cy="260" r="170" fill="none" style="stroke:var(--linea)" stroke-dasharray="2 6" />
  <path class="tray t1" pathLength="1" d="M60 380 C 140 120, 260 120, 300 250 S 430 420, 470 150" fill="none" stroke="url(#g1)" stroke-width="3" stroke-linecap="round"/>
  <path class="tray t2" d="M70 170 C 170 330, 250 400, 330 300 S 420 90, 460 360" fill="none" style="stroke:var(--tinta)" stroke-opacity=".55" stroke-width="2" stroke-dasharray="1 9" stroke-linecap="round"/>
  <g class="nodos">
    <circle cx="60" cy="380" r="6" style="fill:var(--acento)"/>
    <circle cx="470" cy="150" r="6" style="fill:var(--acento-2)"/>
    <circle cx="70" cy="170" r="5" fill="none" style="stroke:var(--tinta)" stroke-width="2"/>
    <circle cx="460" cy="360" r="5" fill="none" style="stroke:var(--tinta)" stroke-width="2"/>
    <circle cx="300" cy="250" r="4" stroke-width="2" style="fill:var(--fondo);stroke:var(--acento)"/>
  </g>
  <circle class="punto p1" r="7" style="fill:var(--acento-2)"><animateMotion dur="9s" repeatCount="indefinite" path="M60 380 C 140 120, 260 120, 300 250 S 430 420, 470 150"/></circle>
  <circle class="punto p2" r="5" style="fill:var(--tinta)"><animateMotion dur="11s" repeatCount="indefinite" path="M70 170 C 170 330, 250 400, 330 300 S 420 90, 460 360"/></circle>
</svg>"""


def hero(d):
    p = d["persona"]
    nombre = p["nombre"].split()
    nombre_html = e(" ".join(nombre[:-1])) + f' <em>{e(nombre[-1])}</em>' if len(nombre) > 1 else e(p["nombre"])
    bio = "".join(f"<p>{e(t)}</p>" for t in p["bio"])
    enlaces = "".join(
        f'<a class="chip" href="{e(l["url"])}" rel="me noopener" target="_blank">{e(l["nombre"])}<span aria-hidden="true">↗</span></a>'
        for l in p["enlaces"]
    )
    pubs = len(d["publicaciones"])
    anios = [x["anio"] for x in d["publicaciones"]]
    revistas = len({x["revista"] for x in d["publicaciones"]})
    stats = [
        (str(pubs), "publicaciones"),
        (str(revistas), "revistas y congresos"),
        (f"{min(anios)}–{max(anios)}", "producción científica"),
    ]
    stats_html = "".join(f'<div class="stat"><strong>{e(a)}</strong><span>{e(b)}</span></div>' for a, b in stats)
    foto = (
        f'<img class="retrato" src="{e(p["foto"])}" alt="Retrato de {e(p["nombre"])}">'
        if p.get("foto") else ""
    )
    return f"""
<header class="hero" id="sobre-mi">
  <div class="wrap hero-grid">
    <div class="hero-txt reveal">
      <p class="eyebrow"><span class="dot"></span>{e(p["cargo"])} · {e(p["institucion"].split(" · ")[0])}</p>
      <h1>{nombre_html}</h1>
      <p class="lema">{e(p["lema"])}</p>
      <div class="bio">{bio}</div>
      <nav class="chips" aria-label="Perfiles">{enlaces}</nav>
    </div>
    <div class="hero-visual reveal">{foto}{HERO_SVG}</div>
  </div>
  <div class="wrap"><div class="stats reveal">{stats_html}</div></div>
</header>"""


def lineas(items, n):
    li = "".join(
        f'<li class="card reveal"><span class="num">{i:02d}</span><h3>{e(x["titulo"])}</h3><p>{e(x["texto"])}</p></li>'
        for i, x in enumerate(items, 1)
    )
    return f"""
<section id="investigacion" class="sec">
  <div class="wrap">
    {etiqueta(n, "Investigación")}
    <h2 class="reveal">En qué trabajo</h2>
    <ol class="lineas">{li}</ol>
  </div>
</section>"""


def publicaciones(items, n):
    items = sorted(items, key=lambda x: x["anio"], reverse=True)
    por_anio = OrderedDict()
    for x in items:
        por_anio.setdefault(x["anio"], []).append(x)

    def pub(x):
        doi = (
            f'<a class="doi" href="https://doi.org/{e(x["doi"])}" target="_blank" rel="noopener">DOI <span aria-hidden="true">↗</span></a>'
            if x.get("doi") else ""
        )
        det = f' · {e(x["detalle"])}' if x.get("detalle") else ""
        dest = ' data-destacada="1"' if x.get("destacada") else ""
        badge = '<span class="badge">Destacada</span>' if x.get("destacada") else ""
        autores = e(x["autores"]).replace("J. Borrell Méndez", "<b>J. Borrell Méndez</b>").replace("J. Borrell,", "<b>J. Borrell</b>,")
        return (
            f'<li class="pub"{dest}>'
            f'<div class="pub-meta"><span class="tag">{e(x.get("tipo", ""))}</span>{badge}</div>'
            f'<h3>{e(x["titulo"])}</h3>'
            f'<p class="autores">{autores}</p>'
            f'<p class="venue"><em>{e(x["revista"])}</em>{det}{doi}</p></li>'
        )

    grupos = "".join(
        f'<div class="anio-grupo reveal"><div class="anio">{a}</div><ul class="pubs">{"".join(pub(x) for x in xs)}</ul></div>'
        for a, xs in por_anio.items()
    )
    return f"""
<section id="publicaciones" class="sec sec-alt">
  <div class="wrap">
    {etiqueta(n, "Publicaciones")}
    <div class="sec-head">
      <h2 class="reveal">Publicaciones</h2>
      <div class="filtros" role="group" aria-label="Filtrar publicaciones">
        <button class="filtro activo" data-f="todas" aria-pressed="true">Todas <span>{len(items)}</span></button>
        <button class="filtro" data-f="destacadas" aria-pressed="false">Destacadas <span>{sum(1 for x in items if x.get("destacada"))}</span></button>
      </div>
    </div>
    <div class="pubs-lista">{grupos}</div>
  </div>
</section>"""


def actualidad(noticias, proyectos, n):
    nl = "".join(
        f'<li class="reveal"><time>{e(fecha_corta(x["fecha"]))}</time>'
        + (f'<a href="{e(x["url"])}" target="_blank" rel="noopener">{e(x["texto"])}</a>' if x.get("url") else f"<span>{e(x['texto'])}</span>")
        + "</li>"
        for x in sorted(noticias, key=lambda x: x["fecha"], reverse=True)
    )
    pl = "".join(
        f'<li class="proyecto reveal"><h3>{e(x["titulo"])}</h3><p>{e(x["texto"])}</p>'
        + (f'<span class="tag">{e(x["periodo"])}</span>' if x.get("periodo") else "")
        + "</li>"
        for x in proyectos
    )
    return f"""
<section id="actualidad" class="sec">
  <div class="wrap">
    {etiqueta(n, "Actualidad")}
    <div class="dos-col">
      <div><h2 class="reveal">Noticias y divulgación</h2><ul class="noticias">{nl}</ul></div>
      <div><h2 class="reveal">Proyectos</h2><ul class="proyectos">{pl}</ul></div>
    </div>
  </div>
</section>"""


def timeline(items, campo):
    return "".join(
        f'<li class="reveal"><span class="periodo">{e(x.get("periodo") or "—")}</span><div>'
        f'<h3>{e(x[campo])}</h3>'
        + (f'<p class="lugar">{e(x["lugar"])}</p>' if x.get("lugar") else "")
        + (f'<p>{e(x["texto"])}</p>' if x.get("texto") else "")
        + "</div></li>"
        for x in items
    )


def trayectoria(d, n):
    return f"""
<section id="trayectoria" class="sec sec-alt">
  <div class="wrap">
    {etiqueta(n, "Trayectoria")}
    <div class="dos-col">
      <div><h2 class="reveal">Docencia y experiencia</h2><ol class="timeline">{timeline(d["trayectoria"], "puesto")}</ol></div>
      <div><h2 class="reveal">Formación</h2><ol class="timeline">{timeline(d["formacion"], "titulo")}</ol></div>
    </div>
  </div>
</section>"""


def contacto(p, n):
    return f"""
<section id="contacto" class="sec contacto">
  <div class="wrap reveal">
    {etiqueta(n, "Contacto")}
    <h2>¿Colaboramos?</h2>
    <p>Proyectos de investigación, transferencia a la industria o dirección de trabajos fin de grado y máster. Escríbeme y hablamos.</p>
    <a class="boton" href="mailto:{e(p["email"])}">{e(p["email"])} <span aria-hidden="true">→</span></a>
  </div>
</section>"""


def page(d):
    p = d["persona"]
    nav = [
        ("investigacion", "Investigación"),
        ("publicaciones", "Publicaciones"),
        ("actualidad", "Actualidad"),
        ("trayectoria", "Trayectoria"),
        ("contacto", "Contacto"),
    ]
    navhtml = "".join(f'<a href="#{i}">{t}</a>' for i, t in nav)
    cuerpo = (
        hero(d)
        + lineas(d["lineas"], 1)
        + publicaciones(d["publicaciones"], 2)
        + actualidad(d["noticias"], d["proyectos"], 3)
        + trayectoria(d, 4)
        + contacto(p, 5)
    )
    desc = e(p["lema"])
    schema = json.dumps({
        "@context": "https://schema.org", "@type": "Person", "name": p["nombre"],
        "jobTitle": p["cargo"], "affiliation": p["institucion"], "email": p["email"],
        "sameAs": [l["url"] for l in p["enlaces"]],
    }, ensure_ascii=False)
    return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(p["nombre"])} · Investigación</title>
<meta name="description" content="{desc}">
<meta name="theme-color" content="#f7f4ee" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#0f1420" media="(prefers-color-scheme: dark)">
<meta property="og:title" content="{e(p["nombre"])}">
<meta property="og:description" content="{desc}">
<meta property="og:type" content="profile">
<link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'><rect width='64' height='64' rx='14' fill='%231c2b4a'/><text x='50%25' y='56%25' text-anchor='middle' dominant-baseline='middle' font-family='Georgia' font-size='30' fill='%23f2b38a'>{e(iniciales(p["nombre"]))}</text></svg>">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,300..700;1,9..144,300..600&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/style.css">
<script>document.documentElement.classList.add('js');document.documentElement.dataset.tema=localStorage.getItem('tema')||'';</script>
<script type="application/ld+json">{schema}</script>
</head>
<body>
<a class="skip" href="#main">Saltar al contenido</a>
<div class="progreso" aria-hidden="true"></div>
<div class="topbar"><div class="wrap topbar-in">
  <a class="marca" href="#sobre-mi"><span class="mono">{e(iniciales(p["nombre"]))}</span>{e(p["nombre"])}</a>
  <nav class="menu" aria-label="Secciones">{navhtml}</nav>
  <button class="tema" type="button" aria-label="Cambiar entre modo claro y oscuro"><span class="sol">☀</span><span class="luna">☾</span></button>
</div></div>
<main id="main">
{cuerpo}
</main>
<footer class="pie"><div class="wrap pie-in">
  <p>© {date.today().year} {e(p["nombre"])}</p>
  <p>Actualizado el {e(d["actualizado"])} a partir de mi CVN.</p>
</div></footer>
<script src="/app.js" defer></script>
</body>
</html>
"""


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    (OUT / "index.html").write_text(page(DATA), encoding="utf-8")
    for f in (ROOT / "src").iterdir():
        if f.is_file():
            shutil.copy(f, OUT / f.name)
    print(f"Web generada en {OUT}")


if __name__ == "__main__":
    main()
