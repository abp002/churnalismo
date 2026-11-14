"""#9, paso 1: parejas nota → pieza candidatas, puntuadas por contención literal y por TF-IDF.

Uso: uv run --with scikit-learn experimentos/e9/candidatos.py muestra.jsonl.gz salida_dir
La muestra sale de la base con la misma ventana que `analizar` (piezas del 30-10 al 6-11,
notas desde el 28-10). Una pieza puede venir de una nota del mismo día o de hasta 3 días antes.
"""

import gzip
import json
import sys
import zlib
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from churnalismo.comparar import shingles  # noqa: E402

VENTANA_DIAS = 3
MIN_PALABRAS = 80
TOP_TFIDF = 30  # por nota, las piezas más parecidas por vocabulario


def cargar(ruta):
    docs = []
    with gzip.open(ruta, "rt") as f:
        for linea in f:
            d = json.loads(linea)
            if len(d["texto"].split()) >= MIN_PALABRAS:
                docs.append(d)
    return docs


def main():
    ruta, salida = sys.argv[1], Path(sys.argv[2])
    docs = cargar(ruta)
    notas = [i for i, d in enumerate(docs) if d["clase"] == "nota"]
    piezas = [i for i, d in enumerate(docs) if d["clase"] == "medio"]
    dia = [date.fromisoformat(d["dia"]) for d in docs]
    print(f"{len(notas)} notas, {len(piezas)} piezas", flush=True)

    # Literal: índice invertido de los shingles de las notas.
    h_nota = {i: {zlib.crc32(s.encode()) for s in shingles(docs[i]["texto"])} for i in notas}
    indice = defaultdict(list)
    for i, hs in h_nota.items():
        for h in hs:
            indice[h].append(i)
    literal = {}  # (nota, pieza): contención sobre la nota
    for p in piezas:
        c = Counter()
        for h in {zlib.crc32(s.encode()) for s in shingles(docs[p]["texto"])}:
            for n in indice.get(h, ()):
                c[n] += 1
        for n, k in c.items():
            if 0 <= (dia[p] - dia[n]).days <= VENTANA_DIAS and k >= 3:
                literal[(n, p)] = k / len(h_nota[n])
    print(f"{len(literal)} parejas con algo literal", flush=True)

    # TF-IDF con palabras y bigramas; coseno nota-pieza dentro de la ventana.
    vec = TfidfVectorizer(ngram_range=(1, 2), min_df=2, max_df=0.3, sublinear_tf=True, max_features=500_000)
    X = vec.fit_transform(d["texto"] for d in docs)
    Xp = X[piezas]
    dia_p = np.array([dia[p].toordinal() for p in piezas])
    tfidf = {}
    for n in notas:
        sims = (Xp @ X[n].T).toarray().ravel()
        dd = dia_p - dia[n].toordinal()
        sims[(dd < 0) | (dd > VENTANA_DIAS)] = 0
        for k in np.argsort(-sims)[:TOP_TFIDF]:
            if sims[k] > 0:
                tfidf[(n, piezas[k])] = float(sims[k])
    # TF-IDF también de las parejas literales, para tener las dos medidas en todas.
    for (n, p) in literal:
        if (n, p) not in tfidf:
            tfidf[(n, p)] = float((X[p] @ X[n].T).toarray()[0, 0])

    salida.mkdir(parents=True, exist_ok=True)
    with open(salida / "parejas.jsonl", "w") as f:
        for (n, p), t in tfidf.items():
            a, b = docs[n], docs[p]
            if a["grupo"] == b["grupo"]:
                continue
            f.write(json.dumps({"nota": a["id"], "pieza": b["id"], "literal": round(literal.get((n, p), 0.0), 4),
                                "tfidf": round(t, 4), "emisor": a["fuente"], "medio": b["fuente"]}) + "\n")
    print(f"{len(tfidf)} parejas escritas", flush=True)


if __name__ == "__main__":
    main()
