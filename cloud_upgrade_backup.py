import sqlite3,json,shutil
from pathlib import Path
from datetime import datetime
from urllib.parse import urlparse
root=Path("C:/NOVA")
stamp=datetime.now().strftime("%Y%m%d-%H%M%S")
backup=root/"backups"/("upgrade-"+stamp)
backup.mkdir(parents=True)
with sqlite3.connect("file:C:/NOVA/data/nova.db?mode=ro",uri=True) as source:
 with sqlite3.connect(backup/"nova.db") as target:source.backup(target)
 metadata={"tables":[r[0] for r in source.execute("select name from sqlite_master where type='table'")],"migration":source.execute("select version_num from alembic_version").fetchall(),"ai":[]}
 for uid,settings,secret in source.execute("select id,settings,secret from users"):
  cfg=json.loads(settings);metadata["ai"].append({"user_id":uid,"has_key":bool(secret),"model":cfg.get("model"),"api_host":urlparse(cfg.get("api_base","")).hostname})
for file in ("server-config.json","Caddyfile","secrets/master.key"):
 src=root/file
 if src.exists():
  dest=backup/file;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dest)
metadata["backup"]=str(backup)
(backup/"inventory.json").write_text(json.dumps(metadata,ensure_ascii=False),encoding="utf-8")
print(json.dumps(metadata,ensure_ascii=True))
