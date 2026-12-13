"""Real public-source acceptance; no model credentials or simulated source data."""
import json,sqlite3,secrets,hashlib,uuid,urllib.request,time,sys
from pathlib import Path
from datetime import datetime,timedelta,timezone
ROOT=Path('C:/NOVA')
def seed(root,port,production=False):
    cfg=json.loads((root/'server-config.json').read_text(encoding='utf-8-sig'));token=secrets.token_urlsafe(32);hashed=hashlib.sha256(token.encode()).hexdigest()
    with sqlite3.connect(root/'data/nova.db') as db:
        uid=db.execute('select id from users order by id limit 1').fetchone()[0]
        db.execute('insert into sessions(id,user_id,expires) values(?,?,?)',(hashed,uid,(datetime.now(timezone.utc)+timedelta(minutes=3)).isoformat()))
    def post(path,data):
        req=urllib.request.Request('http://127.0.0.1:'+str(port)+'/api/v1'+path,data=json.dumps(data).encode(),headers={'Content-Type':'application/json','X-Nova-Request':'1','Origin':cfg['public_origin'],'X-Forwarded-Proto':'https','Cookie':'nova_session='+token})
        with urllib.request.urlopen(req,timeout=20) as response:return json.load(response)
    plan=[]
    try:
        for trigger in (['manual'] if production else ['manual','schedule']):
            body={'title':'首次联网采集 · AI 与游戏开发' if production else '隔离真实联网验收 · '+trigger,'topic':'AI 与游戏开发公开动态','sources':[{'kind':'rss','name':'OpenAI 官方新闻','url':'https://openai.com/news/rss.xml'},{'kind':'rss','name':'Godot 官方新闻','url':'https://godotengine.org/rss.xml'}],'active':False,'use_ai':False,'item_limit':5,'lookback_days':14,'timezone':'Asia/Shanghai'}
            sub=post('/research/subscriptions',body)
            if trigger=='manual':
                run=post('/research/subscriptions/'+str(sub['id'])+'/run',{'confirmed':True,'request_id':str(uuid.uuid4())});run_id=run['id']
            else:
                with sqlite3.connect(root/'data/nova.db') as db:db.execute('update subscriptions set active=1,next_at=? where id=?',((datetime.now(timezone.utc)-timedelta(seconds=5)).isoformat(),sub['id']))
                run_id=None
            plan.append({'subscription_id':sub['id'],'trigger':trigger,'run_id':run_id})
    finally:
        with sqlite3.connect(root/'data/nova.db') as db:db.execute('delete from sessions where id=?',(hashed,))
    (root/'research-live-plan.json').write_text(json.dumps(plan),encoding='utf-8');print(json.dumps({'queued_real_source_acceptance':plan,'model_calls_enabled':False,'daily_schedule_enabled_in_production':False}))

def verify(root):
    plan=json.loads((root/'research-live-plan.json').read_text(encoding='utf-8'));deadline=time.monotonic()+100
    while time.monotonic()<deadline:
        results=[]
        with sqlite3.connect(root/'data/nova.db') as db:
            db.row_factory=sqlite3.Row
            for expected in plan:
                run=db.execute('select * from research_runs where subscription_id=? order by id desc limit 1',(expected['subscription_id'],)).fetchone()
                if not run or run['status']!='completed':break
                report=db.execute('select * from research_reports where run_id=?',(run['id'],)).fetchone();items=json.loads(report['items']);checks=json.loads(report['sources'])
                assert run['trigger']==expected['trigger'] and items and all(i['url'].startswith('https://') and i['published_at'] for i in items)
                assert any(c['status']=='ok' for c in checks) and report['mode']=='sources'
                assert db.execute('select count(*) from notifications where occurrence=?',('research:'+str(run['id']),)).fetchone()[0]==1
                results.append({'trigger':run['trigger'],'status':run['status'],'report_id':report['id'],'mode':report['mode'],'sources':checks,'items':[{'title':i['title'],'url':i['url'],'published_at':i['published_at']} for i in items],'notification_count':1})
        if len(results)==len(plan):
            proof={'real_network':True,'model_calls':0,'results':results};(root/'research-live-proof.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(proof,ensure_ascii=True));return
        time.sleep(1)
    raise SystemExit('Real network research acceptance did not complete within 100 seconds')
if __name__=='__main__':
    mode=sys.argv[1];root=ROOT if mode.startswith('live') else ROOT/'staging-v03'
    if mode in ('stage-seed','live-seed'):seed(root,8765 if root==ROOT else 18765,root==ROOT)
    else:verify(root)
