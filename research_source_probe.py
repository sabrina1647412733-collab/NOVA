import json,urllib.request,concurrent.futures,xml.etree.ElementTree as ET
targets=['https://openai.com/news/rss.xml','https://godotengine.org/rss.xml','https://github.blog/ai-and-ml/feed/','https://api.github.com/search/repositories?q=topic:ai-agent&sort=updated&per_page=3']
def fetch(url):
 try:
  req=urllib.request.Request(url,headers={'User-Agent':'NOVA/0.3 source check','Accept':'application/json,application/rss+xml,application/xml'})
  with urllib.request.urlopen(req,timeout=20) as r:raw=r.read(2000000);status=r.status
  if 'api.github.com' in url:
   data=json.loads(raw);items=[{'title':x['full_name'],'date':x['pushed_at']} for x in data.get('items',[])[:2]]
  else:
   doc=ET.fromstring(raw);items=[{'title':x.findtext('title'),'date':x.findtext('pubDate')} for x in doc.findall('.//item')[:2]]
  return {'url':url,'status':status,'items':items,'bytes':len(raw)}
 except Exception as exc:return {'url':url,'error_type':type(exc).__name__}
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:print(json.dumps(list(pool.map(fetch,targets)),ensure_ascii=True))
