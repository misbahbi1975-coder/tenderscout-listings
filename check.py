"""Checks listings.json before it goes live. Run: python3 check.py"""
import json,re,sys,datetime
from urllib.parse import urlparse
d=json.load(open('listings.json',encoding='utf8'));e=[];today=datetime.date.today()
try: datetime.datetime.strptime(d['batch'],'%d %b %Y')
except Exception: e.append('batch must look like 30 Dec 2026')
need={'jobs':['title','org','cat','loc','area','pay','contract','closes','source','url'],'tenders':['title','org','cat','area','stage','value','closes','ref','source','url']}
for k,f in need.items():
    seen=set()
    for i,x in enumerate(d[k]):
        w=f'{k}[{i}] {x.get("title")}'
        for n in f:
            if not str(x.get(n,'')).strip(): e.append(f'{w}: {n} missing')
        try:
            c=datetime.date.fromisoformat(x['closes'])
            if c<today-datetime.timedelta(days=14): e.append(f'{w}: closed over 14 days ago, remove it')
            if c>today+datetime.timedelta(days=400): e.append(f'{w}: closing date looks wrong')
        except Exception: e.append(f'{w}: bad closing date')
        u=urlparse(x.get('url',''))
        if u.scheme!='https' or not u.netloc: e.append(f'{w}: needs an https link')
        if re.search(r'[<>]|@',x['title']+x['org']): e.append(f'{w}: odd characters')
        key=(x['url'],x['title'],x.get('loc'))
        if key in seen: e.append(f'{w}: duplicate')
        seen.add(key)
    n=sum(x['closes']>=today.isoformat() for x in d[k]);print(k,len(d[k]),'listed,',n,'open')
    if n<20: e.append(f'{k}: only {n} open, do not publish without checking')
print('\n'.join(e) or 'OK');sys.exit(bool(e))
