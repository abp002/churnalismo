# churnalismo

Cuánto texto publican igual los medios españoles y de dónde sale: de una agencia, de un
comunicado de prensa o de un origen que no se ha podido identificar.

**Web: <https://alejandroborrego.dev/churnalismo/>**. Muestra qué medios publican el mismo texto,
las parejas que más comparten y los comunicados de prensa que salen como noticia, con el
porcentaje de cada uno que aparece palabra por palabra.

## Qué se ha visto

En la semana de muestra (del 30 de octubre al 6 de noviembre de 2026) se leyeron unas 68.500
noticias de 41 medios. Una de cada nueve lleva al menos la mitad de su texto igual que otra
noticia de un medio de otra empresa o que un comunicado.

- Entre medios **no hay «quién copia a quién»**. Se revisaron 60 casos en los que un medio
  publicó después que otro, y en todos los dos habían recibido el mismo texto (sobre todo de
  agencia). Por eso el texto compartido se cuenta sin dirección.
- Los comunicados de prensa sí tienen dirección: el comunicado sale antes. Son alrededor del
  1 % de las noticias, contando solo los 37 organismos que se leen.

Las cifras son un mínimo: solo se leen los medios que se dejan leer gratis y no se detecta lo
reescrito con otras palabras.

## Cómo funciona

1. **Recoger.** Un recolector descubre noticias en portadas, sitemaps y RSS, respeta
   `robots.txt`, se identifica con su propio user-agent y extrae el texto con `trafilatura`.
   Los comunicados llegan de las salas de prensa o por correo. Los medios y los emisores
   están en `fuentes/`.
2. **Comparar.** Cada texto se trocea en secuencias de cinco palabras. Dos piezas coinciden si
   comparten la mitad o más del texto de la más corta, y al menos 80 palabras. No cuenta lo
   que se repite entre medios de una misma empresa.
3. **Atribuir.** Cada noticia compartida se asigna a un solo origen, en este orden:
   comunicado, agencia (por la firma, o por Colpisa en los diarios a los que sirve) o sin
   identificar.
4. **Exportar.** `churnalismo exportar` escribe un JSON por semana que no lleva el texto de
   ninguna noticia, solo cifras, titulares y enlaces. La web (Astro, estática) se construye
   a partir de él.

El diseño, las decisiones y lo que se descartó están en `docs/plano.md`, y los experimentos
en `experimentos/`.

```
uv run churnalismo recoger            # una pasada por todas las fuentes
uv run churnalismo analizar --desde 2026-10-30 --hasta 2026-11-06
uv run churnalismo exportar --desde 2026-10-30 --hasta 2026-11-06 > web/src/data/semanas/2026-10-30.json
cd web && pnpm install && pnpm build
```

Necesita PostgreSQL (`DATABASE_URL`). Los tests se lanzan con `.claude/code/run.sh test`, que
levanta una base desechable en Docker.

## Licencia

El código tiene licencia MIT. Los titulares y enlaces que enseña la web pertenecen a cada medio.
