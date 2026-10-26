import json, re, collections, itertools
N=json.load(open('noticias.json')); P=json.load(open('notas.json'))
# dedup por url
seen=set(); N=[x for x in N if not (x['url'] in seen or seen.add(x['url']))]
def toks(t, sin_citas=False):
    if sin_citas: t=re.sub(r'[«"“][^»"”]{0,600}[»"”]',' ',t)
    return re.findall(r'\w+',t.lower())
def sh(t,**k):
    w=toks(t,**k); return {' '.join(w[i:i+5]) for i in range(len(w)-4)}
for x in N+P: x['S']=sh(x['texto']); x['Sq']=sh(x['texto'],sin_citas=True)
MIN=76
def cont(a,b,key='S'):
    i=len(a[key]&b[key]); return i, i/max(1,min(len(a[key]),len(b[key])))
# inverted index para candidatos
idx=collections.defaultdict(set)
for k,x in enumerate(N):
    for s in x['S']: idx[s].add(k)
pares=[]
for k,x in enumerate(N):
    cnt=collections.Counter()
    for s in x['S']:
        if len(idx[s])<30: cnt.update(j for j in idx[s] if j>k)
    for j,c in cnt.items():
        if c<MIN: continue
        y=N[j]
        if y['grupo']==x['grupo']: tipo='mismo grupo'
        else: tipo='distinto grupo'
        i,c1=cont(x,y); iq,cq=cont(x,y,'Sq')
        if c1>=0.5: pares.append((tipo,round(c1,2),round(cq,2),i,x['medio'],y['medio'],x['titulo'],y['titulo']))
notas=[]
for p in P:
    for x in N:
        i=len(p['S']&x['S'])
        if i>=MIN:
            c=i/len(p['S']); cq=len(p['Sq']&x['Sq'])/max(1,len(p['Sq']))
            notas.append((p['emisor'],round(c,2),round(cq,2),i,x['medio'],p['titulo'],x['titulo']))
dg=[p for p in pares if p[0]=='distinto grupo']; mg=[p for p in pares if p[0]=='mismo grupo']
piezas=set()
for p in dg: piezas|={(p[4],p[6]),(p[5],p[7])}
for n in notas:
    if n[1]>=0.5 or True: piezas.add((n[4],n[6]))
print(f"piezas: {len(N)} de {len(set(x['medio'] for x in N))} medios; notas: {len(P)}")
print(f"parejas >=0,5 distinto grupo: {len(dg)} | mismo grupo: {len(mg)} | coincidencias con notas (>=80 palabras): {len(notas)}")
print(f"piezas implicadas: {len(piezas)} = {100*len(piezas)/len(N):.1f} %")
print("\n-- distinto grupo (top 25 por contención) --")
for p in sorted(dg,key=lambda p:-p[1])[:25]: print(p[1],p[2],p[3],p[4],'<->',p[5],'|',(p[6] or '')[:70])
print("\n-- quién aparece en parejas de distinto grupo --")
c=collections.Counter([p[4] for p in dg]+[p[5] for p in dg]); print(c.most_common(20))
print("\n-- mismo grupo --"); print(collections.Counter((p[4],p[5]) for p in mg).most_common(10))
print("\n-- notas --")
for n in sorted(notas,key=lambda n:-n[1])[:25]: print(n[0],n[1],n[2],n[3],n[4],'|',(n[5] or '')[:60],'||',(n[6] or '')[:50])
json.dump({"dg":dg,"mg":mg,"notas":notas},open('resultado.json','w'),ensure_ascii=False)
