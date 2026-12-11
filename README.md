# Web de investigación de Jorge Borrell Méndez

Web estática generada a partir de `data/cv.json`.

- `data/cv.json`: todo el contenido (perfil, líneas, publicaciones, proyectos, trayectoria, formación). Los campos con `"verificar": true` están pendientes de confirmar.
- `src/`: estilos y ficheros estáticos que se copian tal cual.
- `scripts/build.py`: genera `dist/` (sin dependencias, solo Python 3).
- `scripts/cvn_import.py` (pendiente): convertirá el CVN de la FECYT (XML/PDF) en `data/cv.json`.

## Cloudflare Pages
- Build command: `python3 scripts/build.py`
- Output directory: `dist`

## Actualizar
1. Exportar el CVN (editor CVN de la FECYT → XML o PDF).
2. Regenerar `data/cv.json` y hacer push. Cloudflare Pages publica solo.
