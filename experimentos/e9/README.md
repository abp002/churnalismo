# #9: cuánto se pierde con la copia literal

1. `candidatos.py muestra.jsonl.gz dir`: parejas nota → pieza (0 a 3 días) con contención literal y TF-IDF. La muestra es la exportación de la base con la ventana de `analizar` (no va al repo).
2. `estratos.py`: 205 parejas en 7 estratos (`tam_estratos.json`, tamaños de la población) → `seleccion.jsonl`.
3. Etiquetas de Claude leyendo los dos textos → `etiquetas.jsonl`.
4. `metodos.py`: coseno bge-m3 y juez qwen3:8b, en el Ollama del PC → `metodos.jsonl`.
5. `evaluar.py [etiquetas positivas]`: precisión y cobertura ponderadas por estrato.

Resultado y decisión: `docs/plano.md` («Cómo se sabe que funciona» y D13).
