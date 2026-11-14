import json, gzip, urllib.request, math, sys
API='http://localhost:21434/api/'
def post(path, body):
    r=urllib.request.Request(API+path, json.dumps(body).encode(), {'Content-Type':'application/json'})
    return json.load(urllib.request.urlopen(r, timeout=600))
sel=[json.loads(l) for l in open('seleccion.jsonl')]
ids={p['nota'] for p in sel}|{p['pieza'] for p in sel}
docs={}
for l in gzip.open('muestra.jsonl.gz','rt'):
    d=json.loads(l)
    if d['id'] in ids: docs[d['id']]=d
def corta(t,n): w=t.split(); return ' '.join(w[:n])
emb={}
for i,(k,d) in enumerate(docs.items()):
    e=post('embed',{'model':'bge-m3','input':corta(d['texto'],1500),'options':{'num_ctx':8192}})['embeddings'][0]
    emb[k]=e
    if i%50==0: print('emb',i,flush=True)
def cos(a,b): return sum(x*y for x,y in zip(a,b))/math.sqrt(sum(x*x for x in a)*sum(y*y for y in b))
PROMPT="""Compara una NOTA de prensa con una PIEZA publicada por un medio. Responde solo con una de estas etiquetas:
copia: la pieza reproduce literalmente una parte sustancial de la nota.
reescrita: la pieza sale de la nota con otras palabras; casi todo su contenido viene de la nota y apenas aporta nada propio.
mismo_origen: mismo anuncio o hecho, toma datos de la nota, pero con aportación propia sustancial.
mismo_tema: mismo asunto general, sin indicios de que salga de esta nota.
sin_relacion: no tienen que ver.

NOTA:
{n}

PIEZA:
{p}

Responde en JSON: {{"etiqueta": "..."}}"""
out=open('metodos.jsonl','w')
for i,p in enumerate(sel):
    n,m=docs[p['nota']],docs[p['pieza']]
    r=post('generate',{'model':'qwen3:8b','prompt':PROMPT.format(n=corta(n['texto'],900),p=corta(m['texto'],900)),
        'format':'json','stream':False,'think':False,'options':{'num_ctx':8192,'temperature':0}})
    try: et=json.loads(r['response'])['etiqueta']
    except Exception: et='?'
    out.write(json.dumps({'par':p['par'],'emb':round(cos(emb[p['nota']],emb[p['pieza']]),4),'llm':et})+'\n'); out.flush()
    if i%20==0: print('llm',i,et,flush=True)
