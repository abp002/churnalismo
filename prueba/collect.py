import re, json, sys, concurrent.futures as cf, requests, trafilatura
from trafilatura import feeds, sitemaps
UA={"User-Agent":"Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/130 Safari/537.36"}
MEDIOS={ # dominio: grupo
"elpais.com":"Prisa","cincodias.elpais.com":"Prisa","elmundo.es":"Unidad Editorial","expansion.com":"Unidad Editorial",
"abc.es":"Vocento","diariovasco.com":"Vocento","lasprovincias.es":"Vocento","elcorreo.com":"Vocento","ideal.es":"Vocento","diariosur.es":"Vocento",
"lavanguardia.com":"Godó","20minutos.es":"Henneo","heraldo.es":"Henneo","larazon.es":"Planeta","okdiario.com":"OKDiario",
"elespanol.com":"El Español","infolibre.es":"infoLibre","diariodesevilla.es":"Joly","theobjective.com":"The Objective",
"eldiario.es":"eldiario.es","vozpopuli.com":"Vozpópuli","europapress.es":"Europa Press","elconfidencial.com":"El Confidencial",
"publico.es":"Público","elperiodico.com":"Prensa Ibérica","levante-emv.com":"Prensa Ibérica","farodevigo.es":"Prensa Ibérica",
"lne.es":"Prensa Ibérica","eleconomista.es":"Editorial Ecoprensa","libertaddigital.com":"Libertad Digital","elindependiente.com":"El Independiente",
"eldebate.com":"El Debate","rtve.es":"RTVE","cadenaser.com":"Prisa","cope.es":"COPE"}
SKIP=re.compile(r'(/tag/|/autor|/author|/video|/videos/|directo|/live|/opinion/|horoscopo|/fotos/|/galeria|sitemap|\.xml$)')
def urls_of(d):
    home=f"https://www.{d}/" if d.count('.')==1 else f"https://{d}/"
    u=[]
    try: u=feeds.find_feed_urls(home)
    except Exception: pass
    if len(u)<10:
        try: u+=sitemaps.sitemap_search(home,max_sitemaps=3)
        except Exception: pass
    u=[x for x in dict.fromkeys(u) if d.split('.')[0] in x and not SKIP.search(x) and len(x.split('/'))>4]
    return u[:50]
def fetch(item):
    d,u=item
    try:
        r=requests.get(u,headers=UA,timeout=20)
        j=trafilatura.extract(r.text,output_format='json',with_metadata=True)
        if not j: return None
        j=json.loads(j); return {"medio":d,"grupo":MEDIOS.get(d,d),"url":u,"titulo":j.get('title'),"fecha":j.get('date'),"texto":j.get('text') or ''}
    except Exception: return None
items=[]
with cf.ThreadPoolExecutor(12) as ex:
    for d,us in zip(MEDIOS, ex.map(urls_of, MEDIOS)):
        print(d,len(us),file=sys.stderr,flush=True); items+=[(d,u) for u in us]
out=[]
with cf.ThreadPoolExecutor(16) as ex:
    for x in ex.map(fetch,items):
        if x and len(x['texto'].split())>=120: out.append(x)
json.dump(out,open('noticias.json','w'),ensure_ascii=False)
print(len(items),'urls',len(out),'piezas')
