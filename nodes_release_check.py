"""Server-local staging/verification. Never prints credentials or user contents."""
import sys,json,sqlite3,hashlib,secrets,urllib.request,shutil
from pathlib import Path
from datetime import datetime,timedelta,timezone

ROOT=Path('C:/NOVA');STAGE=ROOT/'staging-v070'
def digest(db,projection=None):
    result={}
    for (name,) in db.execute("select name from sqlite_master where type='table' and name not like 'sqlite_%' and name!='alembic_version' order by name"):
        columns=projection[name]['columns'] if projection and name in projection else [r[1] for r in db.execute('pragma table_info("'+name+'")')]
        rows=db.execute('SELECT '+','.join('"'+c+'"' for c in columns)+' FROM "'+name+'" ORDER BY id').fetchall()
        result[name]={'columns':columns,'count':len(rows),'sha256':hashlib.sha256(json.dumps(rows,ensure_ascii=True).encode()).hexdigest()}
    return result

def prepare():
    for name in ('data','secrets','logs','tmp'):(STAGE/name).mkdir(parents=True,exist_ok=True)
    with sqlite3.connect('file:C:/NOVA/data/nova.db?mode=ro',uri=True) as source,sqlite3.connect(STAGE/'data/nova.db') as dest:source.backup(dest)
    shutil.copy2(ROOT/'secrets/master.key',STAGE/'secrets/master.key')
    cfg=json.loads((ROOT/'server-config.json').read_text(encoding='utf-8-sig'));cfg['port']=18765
    (STAGE/'server-config.json').write_text(json.dumps(cfg),encoding='utf-8')
    with sqlite3.connect(STAGE/'data/nova.db') as db:before=digest(db)
    (STAGE/'before.json').write_text(json.dumps(before),encoding='utf-8')
    print(json.dumps({'stage_prepared':True,'original_table_counts':{k:v['count'] for k,v in before.items()}}))

def verify(root,port):
    token=secrets.token_urlsafe(32);hashed=hashlib.sha256(token.encode()).hexdigest()
    db=sqlite3.connect(root/'data/nova.db',timeout=20)
    try:
        uid=db.execute('select id from users order by id limit 1').fetchone()[0]
        db.execute('insert into sessions(id,user_id,expires) values(?,?,?)',(hashed,uid,(datetime.now(timezone.utc)+timedelta(minutes=2)).isoformat()));db.commit()
        def get(path):
            req=urllib.request.Request('http://127.0.0.1:'+str(port)+path,headers={'X-Forwarded-Proto':'https','Cookie':'nova_session='+token})
            with urllib.request.urlopen(req,timeout=15) as r:return json.load(r)
        health=get('/api/v1/health');models=get('/api/v1/models')
        assert health['database']=='ok' and health['version']=='0.7.0'
        assert health['scheduler']==(port==8765)
        assert len(models['catalog'])==9
        assert len(get('/api/v1/research/catalog'))==5
        assert {r['app_slug'] for r in get('/api/v1/links/catalog')}=={'wechat','qq','douyin'}
        assert isinstance(get('/api/v1/connectors/devices'),list)
        db.execute('delete from sessions where id=?',(hashed,));db.commit()
        tables=digest(db);unchanged=None
        if root==STAGE:
            before=json.loads((STAGE/'before.json').read_text(encoding='utf-8'));projected=digest(db,before);unchanged=all(projected[k]==v for k,v in before.items());assert unchanged
        print(json.dumps({'health':health,'migration':db.execute('select version_num from alembic_version').fetchone()[0],'catalog_count':len(models['catalog']),'providers':len(models['providers']),'models':len(models['models']),'original_tables_unchanged':unchanged,'counts':{k:v['count'] for k,v in tables.items()}}))
    finally:
        db.execute('delete from sessions where id=?',(hashed,));db.commit();db.close()

if __name__=='__main__':
    if sys.argv[1]=='prepare':prepare()
    elif sys.argv[1]=='stage':verify(STAGE,18765)
    elif sys.argv[1]=='live':verify(ROOT,8765)
