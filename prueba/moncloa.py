import re, requests, sys, json
from lxml import html
UA={"User-Agent":"Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/130 Safari/537.36"}
U="https://www.lamoncloa.gob.es/serviciosdeprensa/notasprensa/Paginas/index.aspx"
s=requests.Session(); s.headers.update(UA)
r=s.get(U); doc=html.fromstring(r.text)
form={i.get('name'):i.get('value','') for i in doc.xpath('//input[@name]') if i.get('type')=='hidden'}
grab=lambda t:set(re.findall(r'(/serviciosdeprensa/notasprensa/[^"\\]+/Paginas/20\d\d/[^"\\]+\.aspx)',t))
links=grab(r.text)
for p in range(2,int(sys.argv[1])+1):
    d=dict(form); d['__CALLBACKID']='ctl00$PlaceHolderMain$DisplayMode$sumarioPaginado$ctl00'; d['__CALLBACKPARAM']=f'1;{p}'
    t=s.post(U,data=d).text; new=grab(t); print(p,len(new),t[:120].replace('\n',' ') if not new else '',file=sys.stderr); links|=new
json.dump(sorted(links),open('notas_urls.json','w'),indent=0); print(len(links))
