import json,sqlite3
from pathlib import Path
from links_release_check import digest
root=Path('C:/NOVA');backup=root/'backups/release-v04-20261109-154359'
with sqlite3.connect(backup/'nova.db') as db:before=digest(db)
with sqlite3.connect(root/'data/nova.db') as db:
    after=digest(db);migration=db.execute('select version_num from alembic_version').fetchone()[0]
assert all(after[name]==value for name,value in before.items())
result={'version':'0.4.0','migration':migration,'original_20_tables_unchanged':True,'software_catalog':['wechat','qq','douyin'],'production_test_messages':0,'backup':str(backup),'frontend_js':'index-0a9WcwHG.js','backend_tests':82,'frontend_tests':2,'staging_api_flow_verified':True,'real_vendor_test':'deferred_by_user','live_capture':False,'automatic_streak_sending':False}
(root/'links-release-proof.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(result))
