import os,sys,sqlite3,shutil,json,hashlib
from pathlib import Path
root=Path('C:/NOVA');backup=Path(os.environ['NOVA_UPGRADE_BACKUP']).resolve()
assert backup.parent==root/'backups' and backup.name.startswith('release-v070-')
if sys.argv[1:]==['restore']:
    source=backup/'nova.db';target=root/'data/nova.db'
else:
    source=root/'data/nova.db';target=backup/'nova.db'
with sqlite3.connect(source) as src,sqlite3.connect(target) as dst:src.backup(dst)
if not sys.argv[1:]:
    (backup/'secrets').mkdir();shutil.copy2(root/'secrets/master.key',backup/'secrets/master.key')
    with sqlite3.connect(target) as db:
        counts={n:db.execute('SELECT COUNT(*) FROM "'+n+'"').fetchone()[0] for (n,) in db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")}
    (backup/'counts.json').write_text(json.dumps(counts),encoding='utf-8')
print(json.dumps({'snapshot':str(target),'restored':bool(sys.argv[1:])}))
