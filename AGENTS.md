# churnalismo

Mide cuánto texto publican igual los medios españoles y de dónde sale (agencia, comunicado o sin
identificar); entre medios no hay dirección (D15). El diseño, las decisiones y lo probado están en `docs/plano.md`:
léelo antes de cambiar nada que no sea una línea.

Issues: abp002/churnalismo

## Stack y piezas

- Python 3.12 con `uv`. `src/churnalismo/`:
  - `descubrir.py`: URLs de pieza desde portadas, listados y feeds (sin red, testeable).
  - `recoger.py`: una pasada por fuente (descubrir, robots.txt, bajar, `trafilatura`, guardar). Se identifica con su propio user-agent.
  - `comparar.py`: shingles de 5 palabras y contención (la lógica que decide qué es copia).
  - `correo.py`: notas que llegan por correo a un buzón suscrito a las salas de prensa (IMAP, en cada vuelta del bucle si hay `CHURN_IMAP_USER`; solo los sin leer de los dos últimos días, 200 por vuelta). Un emisor solo por correo va en `emisores.yaml` con `dominio` y sin listados; `remitentes` añade otros dominios de envío.
  - `analizar.py`: el listón del prerregistro sobre una muestra (candidatos por muestreo de shingles, luego contención exacta).
  - `exportar.py`: el JSON que lee la web (#11), sin textos. Cada pieza implicada va a un solo origen (nota, agencia, sin identificar, por ese orden) y el reparto suma las implicadas de `analizar`. También las `parejas` de medios (sin dirección, sin agencias, contadas por el medio que menos piezas pone, desde `MIN_PAREJA`), los `comunicados` por emisor y, en los ejemplos de notas, qué parte del comunicado lleva literal cada noticia (`literal`).
  - `almacen.py`: PostgreSQL (`piezas`, `pasadas`). El HTML crudo va comprimido con zstd en `$CHURN_DATOS/html/AAAA/MM/DD/`.
- Fuentes en `fuentes/medios.yaml` (con su grupo editorial: la sindicación dentro del grupo no cuenta como copia) y `fuentes/emisores.yaml` (notas de prensa, cada una con su listado y su `patron`).
- Web en `web/` (Astro, estática, D11): portada y página por medio. Clara (papel de periódico desde el 2026-11-30, para no parecerse a censoHinchado en el portfolio; la oscura sigue con `?tema=oscuro`), con la pieza visual en la primera pantalla, poco texto y todo con animación de entrada (`.entra` + IntersectionObserver en `Base.astro`). Habla de «noticias» y «comunicados», no de «piezas» ni «notas». Lee `web/src/data/semanas/*.json` (uno por ventana; enseña el último). La portada (`/`, desde el 2026-11-23) es la red de medios que publican el mismo texto (colocada al construir en `lib/red.ts`), las parejas y los comunicados; la anterior, con el campo de puntos, sigue en `/campo/`; las secciones comunes van en `Origen`, `Medios` y `Preguntas`. Publicada en https://alejandroborrego.dev/churnalismo/ (GitHub Pages: `.github/workflows/pages.yml` la monta al subir a `main`; `base` en `astro.config.mjs`, y los enlaces internos pasan por `ruta()`). Sin `noindex` desde que el repo es público (2026-11-23).

## Comandos

- `.claude/code/run.sh test` — tests; levanta un PostgreSQL desechable en Docker (`churnalismo-test-db`, puerto 55432) para los de integración, que con `uv run pytest -q` a secas se saltan.
- `uv run churnalismo init | recoger [--solo id…] | bucle [--cada 1800] | estado | analizar --desde AAAA-MM-DD --hasta AAAA-MM-DD` (necesita `DATABASE_URL`).
- **Recolector parado desde el 2026-11-30** (`docker compose stop` en `/srv/churnalismo/compose` de la VPS, base y HTML intactos): la web enseña una semana fija y recoger sin H2 no aportaba. Para exportar, arrancar solo `db` y `docker compose run --rm --no-deps recolector churnalismo exportar …`.
- La muestra: `ssh nas "docker exec churnalismo churnalismo analizar --desde 2026-10-30 --hasta 2026-11-06"` (~1 min).
- Datos de la web: `ssh nas "docker exec churnalismo churnalismo exportar --desde 2026-10-30 --hasta 2026-11-06" > web/src/data/semanas/2026-10-30.json`.
- Web: `cd web && pnpm install && pnpm dev` (o `pnpm build`, sale en `web/dist`).
- `./deploy.sh` — tests, sube al NAS (`/volume1/docker/build/churnalismo`) y levanta `churnalismo` + `churnalismo-db` con Docker Compose. La contraseña de la base y las del buzón (`CHURN_IMAP_*`) viven solo en `/volume1/docker/compose/churnalismo/.env`.
- Estado en el NAS: `ssh nas "docker exec churnalismo churnalismo estado"`.

## QA

Nivel: activo

Se testea solo la lógica de negocio que se toque:
- `tests/test_comparar.py`: la contención (asimétrica, insensible a mayúsculas y puntuación, una paráfrasis no es copia literal, quitar citas, textos vacíos).
- `tests/test_correo.py`: correo → nota (emisor por el remitente, texto plano antes que HTML, confirmaciones de suscripción y correos cortos fuera).
- `tests/test_analizar.py`: las reglas del prerregistro (mitad de la nota o de la pieza más corta, 80 palabras, sindicación del grupo fuera, notas fuera del total, el listón).
- `tests/test_descubrir.py`: qué URL es una pieza en una portada sin patrón, que el patrón manda, normalizar sin perder la query útil, subdominios, feeds de la portada y de un RSS.
- `tests/test_exportar.py`: un solo origen por pieza y que el reparto sume, la agencia aparte, con quién comparte (sin dirección), los ejemplos (solo titular y enlace), que no sale ningún texto, y la ventana contra la base de prueba.
