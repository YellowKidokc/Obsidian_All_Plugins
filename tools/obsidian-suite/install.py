"""Local installer. Does not activate plugins, touch credentials or download anything."""
import datetime
import json
import shutil
import sys
from pathlib import Path

def install(vault):
    vault=Path(vault).expanduser().resolve()
    config=vault/'.obsidian'
    if not config.is_dir() or config.is_symlink():
        raise ValueError('Choose the vault folder that contains .obsidian')
    src=Path(__file__).resolve().parent/'plugins'
    root=config/'plugins'
    backup=config/'suite-backups'/datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f')
    files=[]
    for plugin in sorted(src.iterdir()):
        if not plugin.is_dir():continue
        if json.loads((plugin/'manifest.json').read_text(encoding='utf8'))['id']!=plugin.name:
            raise ValueError('Mismatched plugin '+plugin.name)
        for file in plugin.rglob('*'):
            if not file.is_file() or file.name=='data.json' or '__pycache__' in file.parts:continue
            rel=file.relative_to(src)
            target=root/rel
            if file.is_symlink() or not target.resolve().is_relative_to(config) or any(p.is_symlink() for p in (target,*target.parents) if p.is_relative_to(config)):
                raise ValueError('Refusing linked path '+str(rel))
            if target.exists():
                if target.read_bytes()==file.read_bytes():continue
                (backup/rel).parent.mkdir(parents=True,exist_ok=True)
                shutil.copy2(target,backup/rel)
            files.append((file,target))
    for file,target in files:
        target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(file,target)
    print('Installed or updated',len(files),'files in',root)
    if backup.exists():print('Previous files saved in',backup)
    print('Reopen Obsidian. Enable Semantic AI, Paper API, Ontology, Concept Maps and Series Workspace. Series API and Typed Links are optional.')

if __name__=='__main__':
    if sys.version_info<(3,10):sys.exit('Install Python 3.10 or later.')
    install(sys.argv[1] if len(sys.argv)>1 else input('Vault folder (with Obsidian closed): ').strip().strip('"'))
