import json,sqlite3,hashlib,sys
from pathlib import Path
root=Path('C:/NOVA');backup=root/'backups'/'release-v03-20261109-045735'
def digest(db,name):
    return hashlib.sha256(json.dumps(db.execute('SELECT * FROM "'+name+'" ORDER BY id').fetchall(),ensure_ascii=True).encode()).hexdigest()
with sqlite3.connect(root/'data/nova.db') as live,sqlite3.connect(backup/'nova.db') as old:
    names=[n for (n,) in old.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' AND name!='alembic_version'")]
    changed=[n for n in names if digest(live,n)!=digest(old,n)]
    result={'compared_original_tables':len(names),'changed_tables':changed,'backup_exists':(backup/'secrets/master.key').exists(),'migration':live.execute('SELECT version_num FROM alembic_version').fetchone()[0]}
    print(json.dumps(result));assert not changed
