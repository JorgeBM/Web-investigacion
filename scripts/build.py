#!/usr/bin/env python3
"""Genera la web estática (dist/) a partir de data/cv.json.

Uso:  python3 scripts/build.py
Sin dependencias externas. Cloudflare Pages lo ejecuta en cada push.
"""
import json
import shutil
from html import escape as e
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = json.loads((ROOT / "data" / "cv.json").read_text(encoding="utf-8"))
OUT = ROOT / "dist"


def iniciales(nombre):
    partes = nombre.split()
    return (partes[0][0] + (partes[1][0] if len(partes) > 1 else "")).upper()


def hero(p):
    foto = (
        f'<img class="foto" src="{e(p["foto"])}" alt="Retrato de {e(p["nombre"])}">'
        if p.get("foto")
        else f'<div class="foto foto-ini" aria-hidden="true">{e(iniciales(p["nombre"]))}</div>'
    )
    bio = "".join(f"<p>{e(t)}</p>" for t in p["bio"])
    enlaces = "".join(
        f'<a href="{e(l["url"])}" rel="me noopener" target="_blank">{e(l["nombre"])}</a>'
        for l in p["enlaces"]
    )
    return f"""
<header class="hero" id="sobre-mi">
  <div class="hero-txt">
    <p class="eyebrow">{e(p["cargo"])} · {e(p["institucion"])}</p>
    <h1>{e(p["nombre"])}</h1>
    <p class="lema">{e(p["lema"])}</p>
    {bio}
    <nav class="enlaces" aria-label="Perfiles">{enlaces}</nav>
  </div>
  {foto}
</header>"""


def lineas(items):
    li = "".join(
        f'<li><span class="num">{i:02d}</span><div><h3>{e(x["titulo"])}</h3><p>{e(x["texto"])}</p></div></li>'
        for i, x in enumerate(items, 1)
    )
    return f'<section id="investigacion"><h2>En qué trabajo</h2><ol class="lineas">{li}</ol></section>'


def publicaciones(items):
    items = sorted(items, key=lambda x: x["anio"], reverse=True)

    def pub(x):
        doi = (
            f' <a class="doi" href="https://doi.org/{e(x["doi"])}" target="_blank" rel="noopener">DOI</a>'
            if x.get("doi")
            else ""
        )
        det = f', {e(x["detalle"])}' if x.get("detalle") else ""
        return (
            f'<li class="pub"><span class="anio">{x["anio"]}</span><div>'
            f'<h3>{e(x["titulo"])}</h3>'
            f'<p class="autores">{e(x["autores"])}</p>'
            f'<p class="venue"><em>{e(x["revista"])}</em>{det}{doi}'
            f' <span class="tag">{e(x.get("tipo", ""))}</span></p></div></li>'
        )

    return (
        '<section id="publicaciones"><h2>Publicaciones</h2>'
        f'<ul class="pubs">{"".join(pub(x) for x in items)}</ul></section>'
    )


def noticias(items):
    li = "".join(
        f'<li><time>{e(x["fecha"])}</time> '
        + (f'<a href="{e(x["url"])}" target="_blank" rel="noopener">{e(x["texto"])}</a>' if x.get("url") else e(x["texto"]))
        + "</li>"
        for x in sorted(items, key=lambda x: x["fecha"], reverse=True)
    )
    return f'<section id="actualidad"><h2>Noticias y divulgación</h2><ul class="lista">{li}</ul></section>'


def proyectos(items):
    li = "".join(
        f'<li><strong>{e(x["titulo"])}</strong>. {e(x["texto"])}'
        + (f' <span class="tag">{e(x["periodo"])}</span>' if x.get("periodo") else "")
        + "</li>"
        for x in items
    )
    return f'<section id="proyectos"><h2>Proyectos en los que participo</h2><ul class="lista">{li}</ul></section>'


def timeline(titulo, ident, items, campo):
    li = "".join(
        f'<li><span class="periodo">{e(x.get("periodo", ""))}</span><div>'
        f'<h3>{e(x[campo])}</h3>'
        + (f'<p class="lugar">{e(x["lugar"])}</p>' if x.get("lugar") else "")
        + (f'<p>{e(x["texto"])}</p>' if x.get("texto") else "")
        + "</div></li>"
        for x in items
    )
    return f'<section id="{ident}"><h2>{titulo}</h2><ol class="timeline">{li}</ol></section>'


def contacto(p):
    return f"""
<section id="contacto" class="contacto">
  <h2>¿Colaboramos?</h2>
  <p>Si te interesa colaborar en un proyecto de investigación, una transferencia a la industria o dirigir un trabajo fin de grado o de máster, escríbeme.</p>
  <p><a class="boton" href="mailto:{e(p["email"])}">{e(p["email"])}</a></p>
</section>"""


def page(d):
    p = d["persona"]
    nav = [
        ("sobre-mi", "Sobre mí"),
        ("investigacion", "Investigación"),
        ("publicaciones", "Publicaciones"),
        ("actualidad", "Actualidad"),
        ("docencia", "Trayectoria"),
        ("contacto", "Contacto"),
    ]
    navhtml = "".join(f'<a href="#{i}">{t}</a>' for i, t in nav)
    cuerpo = (
        hero(p)
        + lineas(d["lineas"])
        + publicaciones(d["publicaciones"])
        + noticias(d["noticias"])
        + proyectos(d["proyectos"])
        + timeline("Docencia y trayectoria", "docencia", d["trayectoria"], "puesto")
        + timeline("Formación", "formacion", d["formacion"], "titulo")
        + contacto(p)
    )
    desc = e(p["lema"])
    return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(p["nombre"])} · Investigación</title>
<meta name="description" content="{desc}">
<meta property="og:title" content="{e(p["nombre"])}">
<meta property="og:description" content="{desc}">
<link rel="stylesheet" href="/style.css">
</head>
<body>
<a class="skip" href="#main">Saltar al contenido</a>
<div class="topbar"><div class="wrap">
  <a class="marca" href="#">{e(p["nombre"])}</a>
  <nav class="menu" aria-label="Secciones">{navhtml}</nav>
</div></div>
<main id="main" class="wrap">
{cuerpo}
</main>
<footer class="wrap pie">
  <p>© {d["actualizado"][:4]} {e(p["nombre"])} · Actualizado el {e(d["actualizado"])} a partir de mi CVN.</p>
</footer>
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
