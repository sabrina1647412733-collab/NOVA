"""Read-only acceptance evidence: counts/booleans, no credentials or private text."""
import sqlite3,json,hashlib
from pathlib import Path
root=Path('C:/NOVA')
db=sqlite3.connect('file:C:/NOVA/data/nova.db?mode=ro',uri=True)
expected='NOVA\u63a5\u6536\u6d4b\u8bd5'
test=db.execute('select count(*),min(capture_method),max(capture_method) from linked_messages where content=?',(expected,)).fetchone()
backup=root/'backups/release-v051-20261109-180415/nova.db'
old=sqlite3.connect('file:'+str(backup)+'?mode=ro',uri=True)
allowed={'connector_devices','connector_sources','connector_peers','linked_messages','app_links','execution_logs'}
unchanged=[];changed=[]
for (name,) in old.execute("select name from sqlite_master where type='table' and name not like 'sqlite_%' and name!='alembic_version'"):
    if name in allowed:continue
    before=old.execute('SELECT * FROM "'+name+'" ORDER BY id').fetchall()
    after=db.execute('SELECT * FROM "'+name+'" ORDER BY id').fetchall()
    (unchanged if before==after else changed).append(name)
print(json.dumps({'version':'0.5.1','test_message_count':test[0],'test_capture_method_valid':test[1:]==('wechat_db','wechat_db'),'selected_peers':db.execute('select count(*) from connector_peers where selected=1').fetchone()[0],'peer_directory_count':db.execute('select count(*) from connector_peers').fetchone()[0],'sources':db.execute('select app_slug,status from connector_sources').fetchall(),'unchanged_other_tables':unchanged,'unexpected_changed_tables':changed,'qq_real_login_verified':False,'douyin_actual_send_verified':False}))
