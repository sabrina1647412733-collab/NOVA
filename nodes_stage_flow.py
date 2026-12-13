"""Staging protocol fixture, not a claim of real QQ/WeChat account capture."""
import json,sqlite3,hashlib,secrets,urllib.request,urllib.error
from pathlib import Path
from datetime import datetime,timedelta,timezone
root=Path('C:/NOVA/staging-v061');db=sqlite3.connect(root/'data/nova.db',timeout=20);uid=None;token=secrets.token_urlsafe(32)
def api(path,body=None,credential=None,method=None):
    headers={'X-Forwarded-Proto':'https','Origin':'https://47.114.60.34','X-Nova-Request':'1','Content-Type':'application/json','Cookie':'nova_session='+token}
    if credential:headers['Authorization']='Bearer '+credential
    request=urllib.request.Request('http://127.0.0.1:18765/api/v1'+path,data=json.dumps(body).encode() if body is not None else None,method=method,headers=headers)
    with urllib.request.urlopen(request,timeout=20) as response:return json.load(response)
try:
    uid=db.execute('insert into users(username,password,settings,secret) values(?,?,?,?)',('isolated-node-'+secrets.token_hex(5),'!','{"windows_notifications":false}','')).lastrowid
    db.execute('insert into sessions(id,user_id,expires) values(?,?,?)',(hashlib.sha256(token.encode()).hexdigest(),uid,(datetime.now(timezone.utc)+timedelta(minutes=5)).isoformat()));db.commit()
    device=api('/connectors/devices',{'confirmed':True,'name':'隔离协议验收节点'});credential=device['token']
    for app in ('qq','wechat'):
        api('/connectors/device/source',{'app_slug':app,'account_key':'isolated-fixture','account_label':'测试协议源，非真实账号','status':'online','peers':[{'peer_key':'only-test','name':'隔离测试对象','kind':'group'}]},credential)
    peers=api('/connectors/peers');assert len(peers)==2 and not any(p['selected'] for p in peers)
    for peer in peers:
        peer=api('/connectors/peers/'+str(peer['id']),{'confirmed':True,'selected':True},method='PUT')
        event={'peer_id':peer['id'],'revision':peer['revision'],'event_key':'test-1','content':'隔离协议验收，请核对清单。非真实聊天。'}
        first=api('/connectors/device/events',event,credential)
        assert api('/connectors/device/events',event,credential)['id']==first['id']
    rows=api('/links/messages')['items'];assert {r['capture_method'] for r in rows}=={'onebot_event','wechat_uia'}
    backup=api('/backup/export',{'confirmed':True});assert backup['version']==5
    api('/backup/restore?confirmed=true',backup)
    try:api('/connectors/device/scopes',credential=credential);raise AssertionError('device not revoked')
    except urllib.error.HTTPError as exc:assert exc.code==401
    print(json.dumps({'staging_protocol_flow':True,'two_sources':True,'default_scope_empty':True,'event_idempotence':True,'live_provenance_preserved':True,'restore_revokes_device':True,'real_accounts_verified':False}))
finally:
    if uid is not None:
        names=[row[0] for row in db.execute("select name from sqlite_master where type='table' and name not like 'sqlite_%'")]
        for name in names:
            if 'user_id' in [row[1] for row in db.execute('pragma table_info("'+name+'")')]:db.execute('delete from "'+name+'" where user_id=?',(uid,))
        db.execute('delete from users where id=?',(uid,));db.commit()
    db.close()
