---
plano: churnalismo
tipo: datos           # app | herramienta | juego | datos | otro
estado: diseñando     # diseñando | listo | en obra | descartado
actualizado: 2026-11-14
recorrido: probado 2026-10-26 # pendiente | probado AAAA-MM-DD
panel: pendiente      # pendiente | pasado AAAA-MM-DD
apartados:            # vacío | borrador | cerrado | no aplica, en el orden de los ### del texto
  vision: cerrado
  problema: cerrado
  estado-del-arte: cerrado
  lo-que-no-es: cerrado
  apetito: cerrado
  funcionalidades: borrador
  uso: borrador
  pantallas: borrador
  exito: cerrado
  principios: cerrado
  arquitectura: borrador
  datos: borrador
  decisiones: borrador
  despliegue: borrador
  seguridad: borrador
  qa: cerrado
  hitos: borrador
  riesgos: borrador
  preguntas: borrador
  escaparate: borrador
---

<!-- Plano hecho con /plano (~/.claude/skills/plano). La Bitácora lee este fichero:
     - El estado de cada apartado va arriba, en `apartados`, en el mismo orden que los ###.
     - Cada apartado es un ### y nada más lo es: los subtítulos de dentro van con ####.
     - Las preguntas son casillas. Las que impiden empezar llevan **Bloquea**.
     - Las decisiones, los hitos y los riesgos van en sus tablas, sin cambiar las columnas.
     - Un cambio hecho después de `en obra` lleva la fecha y el issue que lo causó. -->

# churnalismo

> Mide cuánto texto comparten los medios españoles y de dónde sale (agencia, nota de prensa u origen sin identificar), con la prueba lado a lado.

## 1. Por qué

### Visión

Un observatorio que recoge a diario las noticias de todos los medios españoles que se puedan
leer gratis y las notas de prensa de Gobierno, administraciones, partidos y empresas, y señala
cuánto texto comparten los medios españoles y de dónde sale: agrupa los textos casi idénticos
entre medios para destapar el origen común (agencia, acuerdo de contenidos, nota de prensa) y,
cuando la nota se tiene, señala la copia literal (demostrable párrafo a párrafo) o reescrita
(probable, con las pruebas). Desde el 2026-11-14 (D14) el foco es el texto compartido entre
medios; las notas son la parte con dirección clara, no el producto entero. Lo distingue de lo que existe que cubre España,
todos los medios y no solo dos, y que funciona de forma continua y no como estudio puntual.

### Problema y para quién

Hoy no se sabe qué parte de lo que publica la prensa española es una nota de prensa con otra
firma. El único dato cuantitativo es de 2014, con dos diarios y solo breves de economía.
**Para el público general** (decidido el 2026-10-26): una web pública que enseña, por medio,
qué parte de lo que publica es texto compartido y de dónde sale, de quién vienen las notas y
cada caso con la prueba lado a lado. Desde D15 no hay ranking de «quién copia a quién». Al ser
pública y señalar a medios, los falsos positivos son el mayor riesgo: nada se publica sin
umbral calibrado a mano.

### Qué existe ya

- **Churnalism.com (Reino Unido, Media Standards Trust, 2011)**: pegabas una nota y la
  comparaba con la prensa nacional británica; marcaba más de un 20 % de coincidencia. Cerró por
  falta de financiación. Su motor era SuperFastMatch y los rastreadores de notas, uno por
  fuente ([pr_scrapers](https://github.com/mediastandardstrust/pr_scrapers),
  [publicity_machine](https://github.com/mediastandardstrust/publicity_machine)). **Qué falló:**
  mantenimiento y dinero, no la técnica. **Qué se copia:** la vista lado a lado y el umbral de
  coincidencia sobre la nota.
- **Churnalism US (Sunlight Foundation, 2013)**: extensión de navegador sobre la misma idea
  ([repo](https://github.com/sunlightlabs/churnalism_us)). Muerto.
- **Estudio de Martínez, Micó y Pozo** ([Anàlisi 59, 2018](https://analisi.cat/article/download/n59-martinez-mico-pozo/3143-pdf-es);
  [tesis «Copia y pega»](https://www.tdx.cat/bitstream/handle/10803/399219/Tesi_Jesus_Martinez_Fernandez.pdf)):
  breves de economía de El Mundo y La Vanguardia, primer semestre de 2014, con DetectPlagiarism;
  similitud media 0,41 frente a un umbral de copia de 0,35. Es de URL/UAB/UPC, **no de la URV**
  como se creía. Puntual y con dos medios.
- **Estudio comparativo de dos diarios** ([Estudios sobre el Mensaje Periodístico](https://revistas.ucm.es/index.php/ESMP/article/view/67301)):
  otro análisis académico puntual.
- **churnalism-report (Corea, 2026)** ([repo](https://github.com/sdkparkforbi/churnalism-report)):
  prueba estadística de sincronización entre medios en dos casos concretos. Mismo espíritu, otro país.
- En GitHub no hay nada para España (búsqueda del 2026-10-26).

### Lo que no es

- No mira medios de fuera de España.
- No usa fuentes de pago (teletipos de EFE o Europa Press, MyNews, corpus de ELRA).
- No juzga si copiar una nota está mal: mide y enseña la prueba.
- No dice qué medio copia a otro: entre medios el texto compartido viene de agencias o notas (D15).
- No publica las firmas de los periodistas: todo va agregado por medio.
- La detección de textos redactados con IA queda para después de la v1.

### Apetito

Sin límite de tiempo mientras el proyecto demuestre que mide algo real. Gratis: rastreo en el NAS
(IP de casa), web en Cloudflare Pages (comprobar que no pide tarjeta), PC solo para embeddings.

## 2. Qué tendrá

### Funcionalidades

| Funcionalidad | v1 | Después | Nunca |
|---|---|---|---|
| Recolector continuo de ~40 medios y ~40 emisores (hecho) | ✓ | | |
| Por medio y semana: % de piezas con texto compartido, por origen (nota, agencia, sin identificar) | ✓ | | |
| Página de caso: la pieza junto a su nota o su gemela, con los pasajes comunes marcados | ✓ | | |
| Por emisor: qué notas se publican más y en qué medios | ✓ | | |
| Reescrituras de nota marcadas como «probable», aparte de la copia literal (D13) | ✓ | | |
| Metodología pública con la precisión medida y lo que no se ve | ✓ | | |
| Buscador «pega una nota» | | ✓ | |
| Más medios por grupo y medios en catalán, euskera o gallego | | ✓ | |
| Tendencia de textos con IA por medio (D5) | | ✓ | |
| Ranking de qué medio copia a otro | | | ✓ (D15) |
| Nota o puntuación de calidad de un medio | | | ✓ |

### Un uso entero, paso a paso

#### Muestra del 2026-10-26 (rama `prueba/muestra`, no se fusiona)

- **Qué se hizo**: 1.043 piezas de 26 medios (de 35 intentados: 9 no dieron enlaces con el
  descubridor genérico) sacadas de RSS y sitemaps, casi todas del mismo día; 57 notas (La Moncloa
  de octubre y comunicados de Europa Press). Contención de 5-shingles, mínimo 80 palabras.
- **Resultado**: el 2,7 % de las piezas comparte la mitad o más de su texto con otro medio de
  distinto grupo; **0 coincidencias con notas**. Por el listón del prerregistro (< 3 %), toca
  replantear.
- **Por qué no vale como veredicto sobre las notas**: las notas de La Moncloa eran del 2 al 22 de
  octubre y las piezas del 26, así que no podían coincidir. Además el índice central de La Moncloa
  solo lista unas 26 notas al mes: cada ministerio publica en su propia web.
- **Lo que sí enseña**:
  - La copia entre grupos distintos es casi toda **teletipo de agencia**: el texto de Microsoft
    idéntico al 98 % en El Mundo, ABC y El Debate; Europa Press calcada en El Español y Diario de
    Sevilla.
  - La **sindicación dentro del grupo** es masiva: 116 parejas, casi todas de Vocento (Ideal, Sur,
    Diario Vasco, Las Provincias, El Correo). D8 queda confirmada.
  - **Contraprueba con la fuente correcta (mismo día)**: la nota de Telefónica sobre la entrada en
    OGA, sacada de su sala de prensa, está en un **85 %** dentro de la pieza de Expansión (82 % sin
    citas, ~324 palabras literales) y en un **75 %** en la de La Vanguardia. La copia de notas
    existe y se mide; la primera muestra no la vio porque no tenía esa fuente.
  - Quitar las citas baja poco la contención en las copias de verdad (0,98 → 0,98) y mucho en las
    falsas (0,50 → 0,06): sirve para separar.

### Pantallas

Sin bocetos aún; se hacen en H1. Son cinco páginas estáticas:

- **Portada**: la cifra de la semana (qué parte de las piezas comparte texto y de dónde sale) y la tabla de medios, ordenable.
- **Medio**: su reparto semanal por origen, su evolución y sus casos.
- **Emisor**: sus notas de la semana y en qué medios salieron, literal o reescrita.
- **Caso**: los dos textos lado a lado con los pasajes comunes marcados, enlaces a los originales y la medida.
- **Metodología**: cómo se mide, la precisión de cada método (#9), lo que no se ve y los límites.

### Cómo se sabe que funciona

#### Listón para publicar (escrito el 2026-11-14, antes de H3)

Antes de abrir la web, Claude revisa 100 casos al azar de los que la web enseña. Lo marcado como
copia literal tiene que acertar en el 95 % o más, y lo marcado como reescrita probable en el 75 %
o más. Si no llega, ese tipo de caso no se publica hasta corregir el método.

#### Prerregistro de la muestra (escrito el 2026-10-26, antes de ver resultados)

- **Muestra**: las piezas que den los RSS o sitemaps de unos 25 diarios de la v1 en las últimas
  48 h, más las notas de La Moncloa de octubre y los comunicados de Europa Press de esos días.
- **Hipótesis**: hay material de sobra para el ranking: al menos el 10 % de las piezas comparte
  la mitad o más de su texto con una pieza de otro medio de distinto grupo o con una nota.
- **Métrica**: contención de 5-shingles de palabras normalizadas, sobre el texto más corto de la
  pareja (o sobre la nota), con un mínimo de 80 palabras compartidas.
- **Listón y decisión**: si sale el 10 % o más, el diseño sigue como está. Entre el 3 y el 10 %,
  sigue, pero las fuentes de notas pasan a ser la prioridad del H1. Por debajo del 3 %, se
  replantea: el ranking no tendría material.
- **Lectura provisional (27 al 30 de octubre, no es la muestra)**: 33.690 piezas, 11,3 % implicadas.
  Casi todo son copias entre medios de distinto grupo (3.240 piezas), y una parte pasa por Europa
  Press. Solo 10 piezas coinciden con una nota recogida. Mirando a mano las parejas del borde, son
  copias de verdad de un origen común que no recogemos: teletipos y comunicados de empresas (Bankinter),
  del INE, de tribunales o de Cercanías. Para la lectura del 6, el desglose separa notas, agencia y
  medios; para el producto, las fuentes de notas se quedan cortas.
- **Lectura de la muestra (30-10 al 6-11, ejecutada el 2026-11-08)**: 63.275 piezas, 7.641 implicadas = **12,1 %**. Decisión: **sigue como está**. Desglose: 232 piezas con una nota (267 coincidencias), 2.000 con la agencia, 6.686 entre medios de distinto grupo, 843 solo por la agencia. La cifra no está congelada: `analizar` lee la base viva y un día después de cerrar la ventana habían entrado 300 piezas más (62.975 el 2026-11-07, también 12,1 %).
- **Reparto entre La Voz de Galicia y Vocento**: son los dos grupos con más parejas (684). De las 127 piezas de La Voz implicadas, solo 4 son del suplemento XLSemanal; las otras 123 son noticias de España, deportes, economía o internacional con el mismo texto que los diarios de Vocento, lo que apunta a un acuerdo de contenidos o a Colpisa (sin confirmar: no lo declaran en la firma). El prerregistro cuenta «otro grupo» y no se retoca a posteriori; sin esas parejas saldría 11,1 %, la misma decisión. Para el ranking, es otro caso de origen común (#8).
- **Cuánto se pierde con la copia literal (#9, 2026-11-14)**: 205 parejas nota → pieza de la semana de muestra, en estratos por contención literal y TF-IDF, etiquetadas por Claude leyendo los dos textos (copia, reescrita, mismo origen, mismo tema, sin relación). Alejandro no etiqueta a mano; el patrón es de una IA, con ese límite. Sobre «copia o reescrita», con los estratos ponderados: el listón actual (contención ≥ 0,5) tiene 97 % de precisión y solo 33 % de cobertura; TF-IDF ≥ 0,4 da 80 % y 80 %; bge-m3 ≥ 0,85, 73 % y 79 % (no mejora a TF-IDF y gasta el PC); qwen3:8b como juez, 49 % y 48 % (no sirve). Con TF-IDF ≥ 0,4, las piezas que salen de una nota recogida pasan de 230 a 648: el **1,0 %** de 64.679. Siempre como mínimo: solo se ven las notas de 39 emisores. Datos y scripts en `experimentos/e9/`.
- **Quién copia a quién entre medios (#8, 2026-11-14)**: con la hora de publicación sacada del HTML (la tiene el 97 % de las piezas), la regla «copia el que publica 30 min después» señalaba unas 1.500 copias. Claude revisó 60 al azar: **ninguna** era copia de un medio a otro; 42 venían de agencia (sobre todo Colpisa, la de Vocento, en La Voz de Galicia, Heraldo y Diario de Navarra) y 16 de una nota o comunicado. Por eso entre medios no se da dirección (D15). Reparto de la muestra: 233 piezas salen de una nota recogida, 3.865 comparten texto de agencia y 3.142 comparten texto con otro grupo sin origen identificado. Datos en `experimentos/e8/`.

## 3. Cómo se construye

### Principios

- Nada se publica con un método sin precisión medida; la copia literal es prueba y la reescrita, «probable».
- Se enseña, no se juzga: cifras y textos, sin adjetivos sobre los medios.
- Las cifras son mínimos: se dice siempre qué fuentes faltan.
- Gratis y sin saltarse protecciones (D2, D12).
- Del texto ajeno, solo los fragmentos que hacen de prueba y el enlace al original; nunca el artículo entero ni el texto de pago.

### Arquitectura

```mermaid
flowchart LR
  M[Medios y emisores<br>RSS, sitemaps, portadas, correo] --> R[recolector<br>NAS, cada 30 min]
  R --> DB[(PostgreSQL<br>piezas)]
  R --> H[HTML zstd<br>en disco]
  DB --> A[analizar + exportar<br>NAS, una vez al día]
  A --> J[JSON de la semana<br>al repo]
  J --> W[web Astro<br>Cloudflare Pages]
```

- El recolector y la base ya corren en el NAS (Docker Compose).
- `exportar` (nuevo en H1) calcula las coincidencias de los últimos 7 días y escribe un JSON por semana, medio, emisor y caso, con solo los fragmentos de prueba.
- La web es estática (D11): se construye con cada JSON nuevo; no hay backend expuesto.

### Datos

#### Lo probado el 2026-10-26

- **Universo**: 2.873 webs de noticias activas en España en 2021 ([estudio en *Anàlisi*](https://portalcientifico.unav.edu/documentos/649dc435a3a4af6c6b62644d?lang=gl)). No hay censo más reciente.
- **CC-NEWS no sirve**: en un WARC de septiembre de 2026 los medios españoles son ~0,5 % de
  los registros, sin El País ni El Mundo. Unos 10 de 24 diarios bloquean a CCBot.
- **Rastreo propio**: de 24 diarios, 18 dieron texto completo con RSS o sitemap + `trafilatura`.
  El Confidencial, Público, El Periódico y La Opinión de A Coruña abren pero piden un
  descubridor de enlaces mejor. La Voz de Galicia sale corto. EFE da 403.
- **Muros de pago**: casi todos en cliente. El Mundo, ABC, Expansión y El Diario Vasco sirven
  el texto entero en el HTML aunque lo marquen como de pago.
- **Notas de prensa accesibles**: La Moncloa (sala de prensa y RSS), Europa Press Comunicados,
  Comunicae y PR Newswire en español. Business Wire da 403. El 2026-10-30 el RSS de Comunicae
  ya no da nada y se lee su listado; el índice de La Moncloa solo enseña 5 notas (unas 2 al día).
- **Emisores de la muestra (2026-10-30)**: 39, en `fuentes/emisores.yaml` (los 30 primeros, 8 que solo dan RSS: AEAT, AEMET, Castilla-La Mancha, Canarias, CCOO, UGT, Cepyme y BBVA, y la AIReF desde el 2026-10-31). Son 13 ministerios y organismos
  del Gobierno con sala de prensa propia, el INE y el Banco de España, Madrid y Andalucía, PP, Vox y Sumar,
  y seis empresas del IBEX (Telefónica, Repsol, Red Eléctrica, Indra, Inditex y Cellnex).
  Se quedan fuera, por D12 o porque no se pueden leer:
  - **Dan 403:** CNMV, Inclusión, Seguridad Social, Adif, Iberdrola, Sabadell, Mercadona y El Corte Inglés.
  - **Certificado roto:** Agricultura (su cadena acaba en una raíz de la FNMT que no está en certifi ni en macOS; no se añade una raíz a mano). El de Trabajo y la AIReF era solo el intermedio que su servidor no envía: va en `src/churnalismo/intermedios.pem`. La sala de prensa de Trabajo es otra web que solo carga con JavaScript, aunque tiene una API JSON pública (`prensa.mites.gob.es/webPrensa/api/noticia/filtro`); publica unas 4 notas al mes y no merece un lector propio.
  - **Sin enlaces si no se ejecuta JavaScript:** PSOE, CGPJ, Santander, Acciona, ACS, Amadeus, Renfe, la Generalitat Valenciana y la Junta de Castilla y León.
  - **Publica en gallego:** la Xunta.
  - **Por correo** (issue #5): casi ningún organismo público ofrece alta abierta. Sí la ofrecen La Moncloa, el Banco de España, Andalucía, Navarra, Asturias, Repsol, Telefónica, Endesa, Ferrovial, Redeia y el PNV; casi todas tienen captcha, así que el alta se hace a mano. Los correos de prensa salen de la [Agenda de la Comunicación de La Moncloa](https://www.lamoncloa.gob.es/serviciosdeprensa/agendacom/Documents/Agenda2026-2027.pdf).
- **GDELT**: gratis, desde 2015, pero solo artículos con «eventos». Sirve para descubrir dominios.
- **Volumen estimado**: ~2.900 medios × ~30 artículos/día ≈ 90.000 al día, ~1 petición/s.

#### Medios de la v1

Unos 40, elegidos por audiencia y porque dan texto completo gratis. El criterio para crecer es
por **grupo editorial**: los diarios de un mismo grupo comparten CMS, así que un descubridor
sirve para decenas.

- **Nacionales**: El País, El Mundo, ABC, La Vanguardia, El Confidencial, eldiario.es,
  20minutos, La Razón, El Español, OKDiario, Público, infoLibre, The Objective, Vozpópuli,
  El Periódico, Libertad Digital, El Independiente, El Debate, HuffPost.
- **Economía**: Expansión, Cinco Días, El Economista.
- **Radio y televisión**: RTVE, Cadena SER, COPE, Antena 3 Noticias, laSexta.
- **Regionales**: Vocento (El Correo, Diario Vasco, Las Provincias, Ideal, Sur, El Norte de
  Castilla), Prensa Ibérica (Levante-EMV, Faro de Vigo, La Nueva España, La Opinión de A Coruña),
  Joly (Diario de Sevilla), Henneo (Heraldo), La Voz de Galicia, Diario de Navarra.
- **Agencias, como intermediario y no como medio que copia**: Europa Press (web gratis). EFE da 403.
- **Fuera de la v1**: los medios en catalán, euskera o gallego. Una nota en castellano traducida
  no comparte shingles; se mira después con similitud entre idiomas.

**Ojo con la sindicación dentro del grupo**: Vocento o Prensa Ibérica publican la misma pieza
en varios de sus diarios. Eso no es churnalismo: los duplicados del mismo grupo se agrupan
aparte y no cuentan en el ranking.

#### Licencias

El art. 67 TRLPI permite la minería de textos sobre contenido accesible de forma legítima
salvo reserva expresa del titular. Leer el texto de pago escondido en el HTML es zona gris.
Como particular no aplica la excepción de investigación (art. 67.1).

### Decisiones

| # | Decisión | Por qué | Descartado | Fecha |
|---|---|---|---|---|
| D1 | Solo medios españoles | Es lo que le interesa y lo que no existe | Prensa en español de Latinoamérica | 2026-10-26 |
| D2 | Solo fuentes gratis: rastreo propio de RSS, sitemaps y portadas | Gratis antes que de pago, y no depender de nadie | CC-NEWS (no cubre España), MyNews, teletipos de agencia, corpus de ELRA | 2026-10-26 |
| D3 | La copia literal se mide con shingles de palabras y contención sobre la nota; MinHash + LSH para no comparar todo con todo | Objetiva y enseñable; la contención no penaliza que la noticia añada texto | Jaccard simétrico como métrica principal; embeddings para la copia literal | 2026-10-26 |
| D4 | La reescritura se marca como «probable» con citas compartidas, secuencia de cifras y nombres y similitud semántica | Una paráfrasis cambia las palabras, no los hechos | Presentarla como prueba al nivel de la literal | 2026-10-26 |
| D6 | Para el público general: web pública con ranking y casos | Lo que él quiere; es lo vistoso y lo que se comparte | Buscador para periodistas como producto principal (queda como capa posterior); estudio de portfolio como fin | 2026-10-26 |
| D7 | Medios por grupo editorial, empezando por unos 40 de audiencia alta | Un descubridor por CMS de grupo cubre decenas de diarios | Ir medio a medio por la lista de 2.873 | 2026-10-26 |
| D8 | La sindicación dentro del mismo grupo no cuenta como copia | Es reparto interno, no una nota de prensa | Contarla en el ranking | 2026-10-26 |
| D9 | Pipeline en Python 3.12 con `uv`: `httpx` asíncrono + `feedparser` + `trafilatura` para recoger; `datasketch` (MinHash LSH) y `rapidfuzz` para comparar | Las librerías de texto que hacen falta solo existen bien en Python; trafilatura ya probada con 18 de 24 diarios | Node/TS (sin extractor a la altura); Scrapy (sobra para leer RSS y sitemaps) | 2026-10-26 |
| D10 | PostgreSQL para artículos, notas y coincidencias; el HTML crudo comprimido en disco (zstd) para poder reextraer | Lo maneja a nivel funcional (Arkon); aguanta escritura continua y luego una API; reextraer sin volver a pedir | SQLite (un solo escritor con rastreo concurrente); DuckDB como base principal (queda para el análisis sobre exportaciones Parquet) | 2026-10-26 |
| D11 | Web pública estática generada a diario (Astro) a partir de la base | Gratis de servir, sin backend expuesto que mantener ni atacar; el ranking cambia una vez al día | Web con backend en vivo en la v1 (el buscador «pega una nota» llega después) | 2026-10-26 |
| D12 | El recolector se identifica (`churnalismo/0.1` y correo en el user-agent y en `From`) y respeta robots.txt; el user-agent empieza como el de un navegador | Prensa Ibérica filtra todo user-agent que no empiece así aunque su robots.txt permite leer y no hay reserva TDM; así entra sin dejar de decir quién es | Un user-agent solo de robot (deja fuera 5 diarios); hacerse pasar por navegador sin identificarse; saltarse protecciones antibots | 2026-10-26 |
| D13 | Pieza de una nota si contención literal ≥ 0,5 (copia) o TF-IDF de palabras y bigramas ≥ 0,4 con la nota, en la ventana de 0 a 3 días (reescrita probable) | Sobre 205 parejas etiquetadas: 80 % de precisión y 80 % de cobertura, frente al 33 % de cobertura de la literal sola; barato y sin PC | Embeddings bge-m3 (no mejoran), juez qwen3:8b (49 % de precisión), bajar la literal a 0,2 (64 % de cobertura) | 2026-11-14 |
| D14 | El foco pasa a ser el texto compartido entre medios y su origen; las notas quedan como la parte con dirección clara. El recolector sigue | Las piezas que salen de una nota recogida son el 1,0 % (#9), poco para un ranking de «quién copia notas»; el texto compartido entre medios es el 12 % | Seguir solo con las notas; aparcar el proyecto | 2026-11-14 |
| D15 | Entre medios no se dice quién copia: el texto compartido se separa en agencia (Europa Press, firma de agencia, o Vocento con un cliente de Colpisa) y origen sin identificar. Solo la nota da dirección | 0 de 60 parejas con dirección por hora eran copia entre medios (#8) | Dirección por hora de publicación con margen de 30 min | 2026-11-14 |
| D5 | La medición de textos con IA, después de la v1 | Primero lo demostrable; la IA solo se mide como tendencia agregada | Meterla en la v1 | 2026-10-26 |

### Despliegue y operación

- **NAS**: `./deploy.sh` sube y levanta `churnalismo` y `churnalismo-db`; las claves solo en el `.env` del NAS.
- **Exportación diaria**: dentro del bucle, una vez al día; empuja el JSON al repo y Cloudflare Pages construye.
- **Copias**: `pg_dump` semanal a otra carpeta del NAS; el HTML crudo ya está en disco.
- **Avisos**: solo si el recolector pasa 6 h sin guardar nada o la exportación falla; callado si no hay nada.

### Seguridad y datos personales

- Datos personales: las firmas de los periodistas se guardan (vienen en la pieza) pero no se publican.
- El buzón de notas es un Gmail sin importancia; su clave de aplicación vive solo en el `.env` del NAS.
- La web es estática: no hay nada que atacar más allá del hosting.

### QA

Nivel: activo (`AGENTS.md`). Se testea la lógica que decide qué es copia y de dónde sale
(`comparar`, `analizar`, `fechas`, `correo`, `descubrir`) y, desde H1, `exportar` contra una base
de prueba. La precisión de los métodos se mide aparte, con parejas etiquetadas (`experimentos/`).

## 4. Qué harás

### Hitos

| Hito | Qué trae | Hecho cuando |
|---|---|---|
| H0 | Recolector, muestra y métodos medidos (#1 a #9) | Hecho el 2026-11-14 |
| H1 | Esqueleto: `exportar` + web Astro con portada y página de medio en Cloudflare Pages, sin indexar | La URL enseña la semana de muestra con las mismas cifras que `analizar` |
| H2 | Casos lado a lado, emisores, metodología y regeneración diaria | Cada cifra de la portada lleva a sus casos y la web se actualiza sola un día entero sin tocarla |
| H3 | Apertura pública | Pasa el listón para publicar (100 casos revisados) y la web se indexa |

### Riesgos

| Riesgo | Gravedad | Si pasa | Qué se hace | Estado |
|---|---|---|---|---|
| Se publica un falso positivo que señala a un medio | alta | Desmentido y pérdida de crédito | Solo métodos medidos; reescrita como «probable»; listón de 100 casos antes de H3 | decidido |
| El lector toma «texto compartido» por «copia» | alta | Se lee como acusación | D15: sin ranking de copia; la metodología lo explica en cada página | decidido |
| Reclamación por enseñar texto ajeno | media | Retirar casos | Solo fragmentos de prueba y enlace; nada de pago | decidido |
| El origen «sin identificar» es casi la mitad | media | La cifra explica poco | Identificar más: clientes de Colpisa, firmas de EFE, más emisores | abierto |
| Un medio bloquea al recolector | media | Hueco en su serie | D12; la semana sale como «sin datos» | aceptado |
| Se pierde la base | media | Se pierde el histórico | `pg_dump` semanal | abierto |
| Cloudflare Pages pide tarjeta | baja | Buscar otro hosting gratis | Comprobar antes de H1 | abierto |
| El NAS se llena | baja | Para la recogida | ~270 GB al año sobre 5,4 TB libres | aceptado |
| Se abandona por mantenimiento, como el británico | media | Muere | Extracción genérica, sin un extractor por medio | aceptado |

### Preguntas abiertas

- [x] ¿Para quién es? → para el público general (2026-10-26).
- [x] ¿Cuánto tiempo le das? → sin límite si el proyecto merece la pena; máquinas: rastreo en el NAS, web en Cloudflare Pages (2026-10-26).
- [x] **Bloquea** (hecho el 2026-11-08: 12,1 %, sigue como está): rehacer la muestra una semana con notas del mismo periodo (ministerios, comunidades, partidos y salas de prensa del IBEX) y aplicar el listón del prerregistro. La contraprueba de Telefónica (2026-10-26) indica que el objeto se mantiene: notas, no teletipos. La semana va del 2026-10-30 al 2026-11-06: hasta el 30 no había notas y el recolector se reiniciaba en bucle (issues #2 y #3).
- [x] ¿Prensa Ibérica y El Economista? → Prensa Ibérica entra con D12. El Economista queda fuera: su Akamai rechaza también a un navegador por curl y no está en Wayback; entrar exigiría saltarse la protección (2026-10-26).
- [x] ¿Se lee el texto de pago que viene en el HTML o se deja fuera? → se usa para medir, pero nunca se enseña en la web (2026-11-14).
- [ ] ¿PRISA? El País, Cadena SER, Cinco Días y HuffPost dan 403 en la mayoría de pasadas. Hasta el 2026-10-30 el recolector se caía y volvía a arrancar cada ~20 s (issue #3), y las de PRISA, que son las primeras de la lista, se llevaban una petición a la portada en cada arranque. Hay que ver si con el ritmo normal (una pasada cada 30 min) vuelven a abrir. Si no, por D12 quedan fuera.

### Escaparate

La propia web cuando pase H3. En el repo, un README con un caso lado a lado en imagen y las cifras
de la metodología. Una entrada sobria en su web con lo medido y cómo, sin superlativos.
