import json, random, gzip, collections
random.seed(9)
P=[json.loads(l) for l in open('parejas.jsonl')]
def estrato(p):
    L,t=p['literal'],p['tfidf']
    if L>=.5: return 'A'
    if L>=.2: return 'B'
    if L>=.05: return 'C' if t>=.3 else 'D'
    if t>=.3: return 'E'
    if t>=.2: return 'F'
    return 'G'
cupo={'A':30,'B':40,'C':40,'D':20,'E':40,'F':25,'G':10}
por=collections.defaultdict(list)
for p in P: p['estrato']=estrato(p); por[p['estrato']].append(p)
sel=[]
for e,n in cupo.items():
    sel+=random.sample(por[e],min(n,len(por[e])))
json.dump({e:len(v) for e,v in por.items()},open('tam_estratos.json','w'))
ids={p['nota'] for p in sel}|{p['pieza'] for p in sel}
docs={}
for l in gzip.open('muestra.jsonl.gz','rt'):
    d=json.loads(l)
    if d['id'] in ids: docs[d['id']]=d
random.shuffle(sel)
for k,p in enumerate(sel): p['par']=k+1
with open('seleccion.jsonl','w') as f:
    for p in sel: f.write(json.dumps(p)+'\n')
def corta(t,n=900):
    w=t.split(); return ' '.join(w[:n])+(' […]' if len(w)>n else '')
LOTES=7
for b in range(LOTES):
    with open(f'lote{b+1}.md','w') as f:
        for p in sel[b::LOTES]:
            n,m=docs[p['nota']],docs[p['pieza']]
            f.write(f"\n=== PAR {p['par']} ===\n--- NOTA ({n['fuente']}, {n['dia']}) {n['titulo']}\n{corta(n['texto'])}\n--- PIEZA ({m['fuente']}, {m['dia']}) {m['titulo']}\n{corta(m['texto'])}\n")
print(len(sel), collections.Counter(p['estrato'] for p in sel))
