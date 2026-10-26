import re, json, requests, trafilatura, concurrent.futures as cf
UA={"User-Agent":"Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/130 Safari/537.36"}
g=lambda u: requests.get(u,headers=UA,timeout=20).text
urls=[("La Moncloa","https://www.lamoncloa.gob.es"+u) for u in json.load(open('notas_urls.json'))]
rss=g("https://www.lamoncloa.gob.es/Paginas/rss.aspx")
urls+=[("La Moncloa",u) for u in dict.fromkeys(re.findall(r'(https://www\.lamoncloa\.gob\.es/[^\s<"\]]+\.aspx)(?!\?)',rss))]
for p in ["https://www.europapress.es/comunicados/","https://www.europapress.es/comunicados/2/"]:
    urls+=[("Europa Press Comunicados",u) for u in dict.fromkeys(re.findall(r'href="(https://www\.europapress\.es/comunicados/[^"]+\.html)"',g(p)))]
def f(x):
    em,u=x
    try:
        j=json.loads(trafilatura.extract(g(u),output_format='json',with_metadata=True) or 'null')
        return j and {"emisor":em,"url":u,"titulo":j.get('title'),"fecha":j.get('date'),"texto":j.get('text') or ''}
    except Exception: return None
with cf.ThreadPoolExecutor(10) as ex: out=[x for x in ex.map(f,urls) if x and len(x['texto'].split())>=80]
json.dump(out,open('notas.json','w'),ensure_ascii=False); print(len(urls),len(out))
