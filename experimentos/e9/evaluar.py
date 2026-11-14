import json,collections,sys
sel={p['par']:p for p in map(json.loads,open('seleccion.jsonl'))}
E={e['par']:e['etiqueta'] for e in map(json.loads,open('etiquetas.jsonl'))}
M={m['par']:m for m in map(json.loads,open('metodos.jsonl'))}
tam=json.load(open('tam_estratos.json'))
n=collections.Counter(p['estrato'] for p in sel.values())
w={s:tam[s]/n[s] for s in n}
POS=set(sys.argv[1].split(',')) if len(sys.argv)>1 else {'copia','reescrita'}
pares=[k for k in sel if k in M]
def ev(nombre,f):
    tp=fp=fn=0
    for k in pares:
        p=sel[k]; y=E[k] in POS; x=f(p,M[k]); ww=w[p['estrato']]
        tp+=ww*(x and y); fp+=ww*(x and not y); fn+=ww*(y and not x)
    pr=tp/(tp+fp) if tp+fp else 0; rc=tp/(tp+fn) if tp+fn else 0
    print(f"{nombre:42s} precisión {pr:5.0%}  cobertura {rc:5.0%}  parejas positivas estimadas {tp+fp:6.0f}")
print(len(pares),'pares; positivas reales estimadas',round(sum(w[sel[k]['estrato']] for k in pares if E[k] in POS)))
ev('literal >= 0,5 (el actual)',lambda p,m:p['literal']>=.5)
for t in (.3,.2,.1): ev(f'literal >= {t}',lambda p,m,t=t:p['literal']>=t)
for t in (.5,.4,.3): ev(f'tfidf >= {t}',lambda p,m,t=t:p['tfidf']>=t)
for t in (.85,.8,.75,.7): ev(f'embeddings bge-m3 >= {t}',lambda p,m,t=t:m['emb']>=t)
ev('qwen3:8b en todas',lambda p,m:m['llm'] in POS)
ev('literal>=.5, o qwen en zona .05-.5',lambda p,m:p['literal']>=.5 or (p['literal']>=.05 and m['llm'] in POS))
ev('literal>=.5, o qwen si tfidf>=.3',lambda p,m:p['literal']>=.5 or (p['tfidf']>=.3 and m['llm'] in POS))
ev('literal>=.5, o qwen si emb>=.75',lambda p,m:p['literal']>=.5 or (m['emb']>=.75 and m['llm'] in POS))
ev('literal>=.2 o tfidf>=.4',lambda p,m:p['literal']>=.2 or p['tfidf']>=.4)
ev('literal>=.3 o tfidf>=.45',lambda p,m:p['literal']>=.3 or p['tfidf']>=.45)
ev('literal>=.5 o tfidf>=.4',lambda p,m:p['literal']>=.5 or p['tfidf']>=.4)
