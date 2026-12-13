"""Isolated staging-only API acceptance; cleans only this script's temporary user."""
import sqlite3,secrets,hashlib,json,urllib.request,uuid
from datetime import datetime,timedelta,timezone
from pathlib import Path
root=Path('C:/NOVA/staging-v04');db=sqlite3.connect(root/'data/nova.db',timeout=20)
token=secrets.token_urlsafe(32);hashed=hashlib.sha256(token.encode()).hexdigest()
uid=None
def api(path,body=None,method=None):
    request=urllib.request.Request('http://127.0.0.1:18765/api/v1'+path,data=json.dumps(body).encode() if body is not None else None,method=method,headers={'X-Forwarded-Proto':'https','Origin':'https://47.114.60.34','X-Nova-Request':'1','Content-Type':'application/json','Cookie':'nova_session='+token})
    with urllib.request.urlopen(request,timeout=20) as response:return json.load(response)
try:
    uid=db.execute('insert into users(username,password,settings,secret) values(?,?,?,?)',('isolated-links-'+secrets.token_hex(5),'!','{"windows_notifications":false}','')).lastrowid
    db.execute('insert into sessions(id,user_id,expires) values(?,?,?)',(hashed,uid,(datetime.now(timezone.utc)+timedelta(minutes=5)).isoformat()));db.commit()
    link=api('/links/wechat',{'confirmed':True,'keywords':['验收']})
    data={'request_id':str(uuid.uuid4()),'content':'隔离验收文本，不是真实聊天。\n请完成验收清单，截止 2026-12-01T16:00:00+08:00。'}
    message=api('/links/'+str(link['id'])+'/messages',data)
    assert api('/links/'+str(link['id'])+'/messages',data)['id']==message['id']
    analyzed=api('/links/messages/'+str(message['id'])+'/analyze',{'use_ai':False})
    assert analyzed['content']==data['content'] and analyzed['analysis_mode']=='rules'
    action=analyzed['actions'][0]
    confirm={'confirmed':True,'task':{'title':'隔离验收任务','due_at':action['due_at']},'remind':True}
    task=api('/links/actions/'+str(action['id'])+'/confirm',confirm)
    assert api('/links/actions/'+str(action['id'])+'/confirm',confirm)['id']==task['id']
    api('/links/douyin',{'confirmed':True})
    plan=api('/links/streak-plans',{'confirmed':True,'contact_name':'隔离测试对象','local_time':'21:00','timezone':'Asia/Shanghai','active':True})
    assert plan['execution_mode']=='reminder_only' and plan['reminder_available']
    api('/links/streak-plans/'+str(plan['id'])+'/checkin',{'outcome':'skipped'})
    backup=api('/backup/export',{'confirmed':True});assert backup['version']==4
    api('/backup/restore?confirmed=true',backup)
    assert all(not row['enabled'] and not row['allow_ai'] for row in api('/links'))
    assert all(not row['active'] for row in api('/links/streak-plans'))
    print(json.dumps({'stage_api_flow':True,'message_import_idempotent':True,'confirmed_task_and_reminder':True,'streak_reminder_only':True,'v4_restore_permissions_closed':True}))
finally:
    if uid is not None:
        names=[row[0] for row in db.execute("select name from sqlite_master where type='table' and name not like 'sqlite_%'")]
        for name in names:
            columns=[row[1] for row in db.execute('pragma table_info("'+name+'")')]
            if 'user_id' in columns:db.execute('delete from "'+name+'" where user_id=?',(uid,))
        db.execute('delete from users where id=?',(uid,));db.commit()
    db.close()
