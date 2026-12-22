import urllib.request,json,http.cookiejar,datetime as dt
UA={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36","Accept":"application/json, text/plain, */*","Accept-Language":"en-US,en;q=0.9"}
def get(o,u):
    try:
        with o.open(urllib.request.Request(u,headers=UA),timeout=25) as r: return r.status,r.read().decode('utf-8','ignore')
    except urllib.error.HTTPError as e: return e.code,e.read().decode('utf-8','ignore')[:200]
    except Exception as e: return 0,str(e)[:200]
o=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
print('fc',get(o,'https://fc.yahoo.com/')[0]); c,cr=get(o,'https://query1.finance.yahoo.com/v1/test/getcrumb'); print('crumb',c,len(cr))
from urllib.parse import quote
for s in ('AAPL','DIS','LMT','SAP.DE','TUI1.DE'):
    c,t=get(o,f'https://query1.finance.yahoo.com/v10/finance/quoteSummary/{s}?modules=calendarEvents&crumb={quote(cr)}'); print('sum',s,c,t[:420])
c,t=get(o,f'https://query1.finance.yahoo.com/v7/finance/quote?symbols=AAPL,DIS,LMT,AMZN,SAP.DE,TUI1.DE,NKE&crumb={quote(cr)}')
print('v7',c)
try:
    for q in json.loads(t)['quoteResponse']['result']: print({k:v for k,v in q.items() if 'arning' in k or k in('symbol','bid','ask')})
except Exception as e: print(t[:300])
for i in (0,1,7,30):
    d=(dt.date.today()+dt.timedelta(days=i)).isoformat(); c,t=get(o,f'https://api.nasdaq.com/api/calendar/earnings?date={d}'); print('nasdaq',d,c,t[:350])
