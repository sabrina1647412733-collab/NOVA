"""Isolated server-clone Android protocol test; never receives real phone data."""
import json,sqlite3,secrets,hashlib,urllib.request,urllib.error
from datetime import datetime,timedelta,timezone
db=sqlite3.connect('C:/NOVA/staging-v070/data/nova.db',timeout=20);uid=None;token=secrets.token_urlsafe(32)
def api(path,body=None,credential=None,method=None):
 headers={'X-Forwarded-Proto':'https','Origin':'https://47.114.60.34','X-Nova-Request':'1','Content-Type':'application/json','Cookie':'nova_session='+token}
 if credential:headers['Authorization']='Bearer '+credential
 request=urllib.request.Request('http://127.0.0.1:18765/api/v1'+path,data=json.dumps(body).encode() if body is not None else None,headers=headers,method=method)
 with urllib.request.urlopen(request,timeout=20) as response:return json.load(response)
try:
 uid=db.execute('insert into users(username,password,settings,secret) values(?,?,?,?)',('isolated-android-'+secrets.token_hex(5),'!','{}','')).lastrowid
 db.execute('insert into sessions(id,user_id,expires) values(?,?,?)',(hashlib.sha256(token.encode()).hexdigest(),uid,(datetime.now(timezone.utc)+timedelta(minutes=3)).isoformat()));db.commit()
 d=api('/connectors/devices',{'confirmed':True,'name':'隔离Android协议节点'});credential=d['token']
 for app in ('wechat','qq'):
  api('/connectors/device/source',{'app_slug':app,'account_key':'android-notification:isolated','account_label':'隔离通知源','status':'online','peers':[{'peer_key':'test-'+app,'name':'隔离会话，不是真实联系人','kind':'window'}]},credential)
 for p in api('/connectors/peers'):
  p=api('/connectors/peers/'+str(p['id']),{'confirmed':True,'selected':True},method='PUT')
  payload={'peer_id':p['id'],'revision':p['revision'],'event_key':'isolated-1','content':'隔离协议验收：明天检查清单，不是真实消息。'}
  first=api('/connectors/device/events',payload,credential);assert api('/connectors/device/events',payload,credential)['added'] is False
 rows=api('/links/messages')['items'];assert len(rows)==2 and all(r['capture_method']=='android_notification' for r in rows)
 backup=api('/backup/export',{'confirmed':True});api('/backup/restore?confirmed=true',backup)
 assert len(api('/links/messages')['items'])==2
 try:api('/connectors/device/scopes',credential=credential);raise AssertionError('Restore did not revoke')
 except urllib.error.HTTPError as e:assert e.code==401
 with urllib.request.urlopen(urllib.request.Request('http://127.0.0.1:18765/downloads/nova-android.apk',headers={'X-Forwarded-Proto':'https'}),timeout=15) as r:
  data=r.read();assert data[:2]==b'PK';assert r.headers.get_content_type()=='application/vnd.android.package-archive'
 print(json.dumps({'android_source_provenance':True,'event_idempotence':True,'backup_roundtrip':True,'restore_revocation':True,'apk_sha256':hashlib.sha256(data).hexdigest(),'real_phone_tested':False}))
finally:
 if uid:
  names=[r[0] for r in db.execute("select name from sqlite_master where type='table' and name not like 'sqlite_%'")]
  for name in names:
   if 'user_id' in [r[1] for r in db.execute('pragma table_info("'+name+'")')]:db.execute('delete from "'+name+'" where user_id=?',(uid,))
  db.execute('delete from users where id=?',(uid,));db.commit()
 db.close()
