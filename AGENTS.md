# churnalismo

Detecta qué noticias de la prensa española son una nota de prensa copiada o reescrita, de quién
viene y qué medio lo hace más. El diseño, las decisiones y lo probado están en `docs/plano.md`:
léelo antes de cambiar nada que no sea una línea.

Issues: abp002/churnalismo

## Stack y piezas

- Python 3.12 con `uv`. `src/churnalismo/`:
  - `descubrir.py`: URLs de pieza desde portadas, listados y feeds (sin red, testeable).
  - `recoger.py`: una pasada por fuente (descubrir, robots.txt, bajar, `trafilatura`, guardar). Se identifica con su propio user-agent.
  - `comparar.py`: shingles de 5 palabras y contención (la lógica que decide qué es copia).
  - `correo.py`: notas que llegan por correo a un buzón suscrito a las salas de prensa (IMAP, en cada vuelta del bucle si hay `CHURN_IMAP_USER`; solo los sin leer de los dos últimos días, 200 por vuelta). Un emisor solo por correo va en `emisores.yaml` con `dominio` y sin listados; `remitentes` añade otros dominios de envío.
  - `analizar.py`: el listón del prerregistro sobre una muestra (candidatos por muestreo de shingles, luego contención exacta).
  - `almacen.py`: PostgreSQL (`piezas`, `pasadas`). El HTML crudo va comprimido con zstd en `$CHURN_DATOS/html/AAAA/MM/DD/`.
- Fuentes en `fuentes/medios.yaml` (con su grupo editorial: la sindicación dentro del grupo no cuenta como copia) y `fuentes/emisores.yaml` (notas de prensa, cada una con su listado y su `patron`).

## Comandos

- `uv run pytest -q` — tests.
- `uv run churnalismo init | recoger [--solo id…] | bucle [--cada 1800] | estado | analizar --desde AAAA-MM-DD --hasta AAAA-MM-DD` (necesita `DATABASE_URL`).
- La muestra: `ssh nas "docker exec churnalismo churnalismo analizar --desde 2026-10-30 --hasta 2026-11-06"` (~1 min).
- `./deploy.sh` — tests, sube al NAS (`/volume1/docker/build/churnalismo`) y levanta `churnalismo` + `churnalismo-db` con Docker Compose. La contraseña de la base y las del buzón (`CHURN_IMAP_*`) viven solo en `/volume1/docker/compose/churnalismo/.env`.
- Estado en el NAS: `ssh nas "docker exec churnalismo churnalismo estado"`.

## QA

Nivel: activo

Se testea solo la lógica de negocio que se toque:
- `tests/test_comparar.py`: la contención (asimétrica, insensible a mayúsculas y puntuación, una paráfrasis no es copia literal, quitar citas, textos vacíos).
- `tests/test_correo.py`: correo → nota (emisor por el remitente, texto plano antes que HTML, confirmaciones de suscripción y correos cortos fuera).
- `tests/test_analizar.py`: las reglas del prerregistro (mitad de la nota o de la pieza más corta, 80 palabras, sindicación del grupo fuera, notas fuera del total, el listón).
- `tests/test_descubrir.py`: qué URL es una pieza en una portada sin patrón, que el patrón manda, normalizar sin perder la query útil, subdominios, feeds de la portada y de un RSS.
