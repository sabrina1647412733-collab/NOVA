import sqlite3,json
from pathlib import Path
root=Path('C:/NOVA');db=sqlite3.connect('file:C:/NOVA/data/nova.db?mode=ro',uri=True)
result={'version':'0.5.2','migration':db.execute('select version_num from alembic_version').fetchone()[0],
'selected_peer_health':db.execute('select id,last_polled_at,last_received_at from connector_peers where selected=1').fetchall(),
'message_modes':db.execute('select capture_method,analysis_mode,importance,count(*) from linked_messages group by 1,2,3').fetchall(),
'incoming_nonself':db.execute("select count(*) from linked_messages m where capture_method='wechat_db' and sender!='' and not exists(select 1 from connector_sources s where s.user_id=m.user_id and s.app_slug='wechat' and s.account_key='db:' || m.sender)").fetchone()[0],
'positions_published':db.execute('select count(*) from connector_peers where position<999999').fetchone()[0]}
print(json.dumps(result))
