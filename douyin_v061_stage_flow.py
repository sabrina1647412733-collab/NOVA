"""API-only isolated fixture on the migrated production clone; never sends."""
import json,sqlite3,secrets,hashlib,urllib.request,urllib.error
from datetime import datetime,timedelta,timezone
db=sqlite3.connect('C:/NOVA/staging-v061/data/nova.db',timeout=20);uid=None;token=secrets.token_urlsafe(32)
def api(path,body=None,device=None):
    headers={'X-Forwarded-Proto':'https','Origin':'https://47.114.60.34','X-Nova-Request':'1','Content-Type':'application/json','Cookie':'nova_session='+token}
    if device:headers['Authorization']='Bearer '+device
    req=urllib.request.Request('http://127.0.0.1:18765/api/v1'+path,headers=headers,data=json.dumps(body).encode() if body is not None else None)
    with urllib.request.urlopen(req,timeout=15) as r:return json.load(r)
try:
    uid=db.execute('insert into users(username,password,settings,secret) values(?,?,?,?)',('isolated-v061-'+secrets.token_hex(5),'!','{}','')).lastrowid
    db.execute('insert into sessions(id,user_id,expires) values(?,?,?)',(hashlib.sha256(token.encode()).hexdigest(),uid,(datetime.now(timezone.utc)+timedelta(minutes=3)).isoformat()));db.commit()
    d=api('/connectors/devices',{'confirmed':True,'name':'隔离批量计划协议测试'});credential=d['token']
    api('/douyin/device/inventory',{'account_key':'isolated-fixture','label':'隔离协议，不是真实账号','status':'online','identity_version':2,'targets':[{'target_key':k*64,'name':'隔离对象 '+k} for k in ('a','b')]},credential)
    targets=api('/douyin/state')['targets'];assert len(targets)==2
    plans=api('/douyin/plans/batch',{'confirmed':True,'plans':[{'confirmed':True,'target_id':t['id'],'local_time':'09:00','timezone':'Asia/Shanghai','active':False} for t in targets]})['plans'];assert len(plans)==2 and not any(p['active'] for p in plans)
    result=api('/douyin/plans/batch-archive',{'confirmed':True,'ids':[p['id'] for p in plans]});assert result['archived']==2
    state=api('/douyin/state');assert all(p['archived_at'] and not p['active'] for p in state['plans']);assert all(r['kind']=='check' and r['status']=='cancelled' for r in state['runs'])
    print(json.dumps({'batch_creation':True,'batch_deletion':True,'no_send_work_created':True,'migration':'0009','fixture_only':True}))
finally:
    if uid:
        for (name,) in db.execute("select name from sqlite_master where type='table' and name not like 'sqlite_%'").fetchall():
            if 'user_id' in [r[1] for r in db.execute('pragma table_info("'+name+'")')]:db.execute('delete from "'+name+'" where user_id=?',(uid,))
        db.execute('delete from users where id=?',(uid,));db.commit()
    db.close()
