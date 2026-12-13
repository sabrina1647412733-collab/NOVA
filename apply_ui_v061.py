import zipfile,shutil,os
from pathlib import Path
from datetime import datetime
root=Path('C:/NOVA');dest=root/'_internal/frontend/dist';stage=root/'tmp/ui-v061-final'
assert dest.is_dir()
with zipfile.ZipFile(root/'nova-ui-v061.zip') as z:
    assert all((stage/name).resolve().is_relative_to(stage.resolve()) for name in z.namelist())
    z.extractall(stage)
assert (stage/'index.html').is_file()
backup=root/'backups'/('ui-v061-'+datetime.now().strftime('%Y%m%d-%H%M%S'));shutil.copytree(dest,backup)
for p in stage.rglob('*'):
    if not p.is_file() or p.name=='index.html':continue
    target=dest/p.relative_to(stage);target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,target)
shutil.copy2(stage/'index.html',dest/'index.html.new');os.replace(dest/'index.html.new',dest/'index.html')
print('UI_UPDATED '+str(backup))
