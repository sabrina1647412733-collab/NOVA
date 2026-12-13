"""Authorized real model acceptance. Prints counts only; digests stay in NOVA."""
import sqlite3,json,secrets,hashlib,urllib.request,urllib.error
from datetime import datetime,timedelta,timezone
from pathlib import Path
root=Path('C:/NOVA');db=sqlite3.connect(root/'data/nova.db',timeout=20)
users=db.execute('select id from users').fetchall()
assert len(users)==1,'Choose the explicitly authorized user before running'
uid=users[0][0];token=secrets.token_urlsafe(32);hashed=hashlib.sha256(token.encode()).hexdigest()
db.execute('insert into sessions(id,user_id,expires) values(?,?,?)',(hashed,uid,(datetime.now(timezone.utc)+timedelta(minutes=10)).isoformat()));db.commit()
opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
def api(path,body=None):
    headers={'Cookie':'nova_session='+token,'X-Forwarded-Proto':'https','X-Nova-Request':'1','Origin':'https://47.114.60.34','Content-Type':'application/json'}
    request=urllib.request.Request('http://127.0.0.1:8765/api/v1'+path,data=json.dumps(body).encode() if body is not None else None,headers=headers)
    with opener.open(request,timeout=180) as r:return json.load(r)
try:
    period='today';overview=api('/links/inbox?period='+period);assert overview['ai_available']
    evidence={'version':'0.5.4','threads':len(overview['threads']),'messages':overview['message_count'],'actual_model_used':False,'results':[]}
    # User explicitly authorized the configured model for these existing selected chats.
    for thread in overview['threads'][:3]:
        try:
            result=api('/links/inbox/threads/'+thread['key']+'/summarize',{'confirmed':True,'period':period})
            evidence['results'].append({'group_key_prefix':thread['key'][:8],'mode':result['mode'],'summary_saved':bool(result['summary']),'coverage':result['coverage_count'],'total':result['count'],'highlights':len(result['highlights'])})
            evidence['actual_model_used']|=result['mode']=='ai'
        except urllib.error.HTTPError as exc:
            body=json.load(exc);evidence['results'].append({'http_status':exc.code,'error':body.get('detail','')})
    evidence['usage_status_counts']=db.execute("select status,count(*) from model_usage where user_id=? group by status",(uid,)).fetchall()
    (root/'digest-v054-proof.json').write_text(json.dumps(evidence),encoding='utf-8')
    print(json.dumps(evidence))
finally:
    db.execute('delete from sessions where id=?',(hashed,));db.commit();db.close()
