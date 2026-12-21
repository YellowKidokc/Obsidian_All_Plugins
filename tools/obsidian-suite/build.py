"""Build after the existing plugins' production bundles have been compiled."""
import json,sys,shutil,subprocess
from pathlib import Path
here=Path(__file__).resolve().parent
repo=here.parents[1]
dest=Path(sys.argv[1]).resolve()
out=dest/'plugins'
out.mkdir(parents=True,exist_ok=True)
for f in ('install.py','Install.bat','README.md'):
    shutil.copyfile(here/f,dest/f)
for folder in (repo/'plugins').iterdir():
    if not (folder/'manifest.json').exists():continue
    manifest=json.loads((folder/'manifest.json').read_text(encoding='utf-8-sig'))
    p=out/manifest['id']
    p.mkdir(exist_ok=True)
    if manifest['id']=='semantic-ai':manifest['name']='Concept Maps'
    (p/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf8')
    assert (folder/'main.js').is_file()
    for f in ('main.js','styles.css','LICENSE','LICENSE.md'):
        if (folder/f).exists():shutil.copyfile(folder/f,p/f)
base=repo/'docs/api_suite/_SERIES'
reader=repo/'plugins/ontology/reader'
for pid,title,mode,desc in [
    ('paper-api','Paper API','paper','Run paper slots 01–16 via DeepSeek on the open manuscript.'),
    ('series-api','Series API','series','Compare numbered papers with eight DeepSeek tasks.'),
    ('typed-links','Typed Links','refresh','Inspect relationships, rebuild traces offline and export reviewed Markdown.')]:
    p=out/pid
    engine=p/'engine'
    engine.mkdir(exist_ok=True,parents=True)
    (p/'manifest.json').write_text(json.dumps(dict(id=pid,name=title,version='1.0.0',minAppVersion='1.7.2',
        isDesktopOnly=True,author='YellowKidokc',description=desc),indent=2),encoding='utf8')
    subprocess.run([str(repo/'plugins/ontology/node_modules/.bin/esbuild'),'plugin.js','--platform=node','--format=cjs','--bundle','--external:obsidian','--define:SUITE_MODE='+json.dumps(mode),'--outfile='+str(p/'main.js')],cwd=here,check=True)
    for f in [here/'jobs.py',here/'machine.py',reader/'ontology.py',reader/'gate.py']:
        shutil.copyfile(f,engine/f.name)
    if mode!='refresh':
        shutil.copyfile(base.parent/'specs/API16_AND_SAPI08_SPEC.md',engine/'API16_AND_SAPI08_SPEC.md')
        shutil.copyfile(here/'matrix.py',engine/'matrix.py')
    if mode=='refresh':
        libs=Path(sys.argv[2])
        shutil.copytree(libs,engine/'lib',ignore=shutil.ignore_patterns('*.so','*.pyd','bin','__pycache__','*.pyc','tests'),dirs_exist_ok=True)
        shutil.copyfile(repo/'docs/MIND_MAP_ONTOLOGY.md',engine/'MIND_MAP_ONTOLOGY.md')
        (engine/'typed-links').mkdir(exist_ok=True)
        for fname in ['check.py','api15_bridge.py','schema.yaml','README.md']:
            shutil.copyfile(repo/'docs/typed-links'/fname,engine/'typed-links'/fname)
        for f in [reader/'vault.py',here/'local.py',here/'reading_copy.py',here/'semantic_layer.py']:shutil.copyfile(f,engine/f.name)
    if mode=='paper':
        for f in ('api15_run.py','render_graph.py','template.html'):shutil.copyfile(repo/'tools/api15'/f,engine/f)
        for f in ('paper.json','PROCESS.md'):shutil.copyfile(here/f,engine/f)
        shutil.copytree(base/'20_STANDARDS/METHODS',engine/'methods',dirs_exist_ok=True)
    if mode=='series':
        shutil.copyfile(here/'WORD_MATRIX.md',engine/'WORD_MATRIX.md')
        shutil.copytree(base/'30_API_RUNS',engine/'series',dirs_exist_ok=True)
for f in ['GATE.md','reader/ontology.schema.json']:
    shutil.copyfile(repo/'plugins/ontology'/f,dest/Path(f).name)
desktop=dest/'desktop'
shutil.copytree(here/'desktop',desktop,ignore=shutil.ignore_patterns('__pycache__'),dirs_exist_ok=True)
shutil.copytree(repo/'apps/quantum',desktop/'quantum',ignore=shutil.ignore_patterns('__pycache__','.claude','.qp_state'),dirs_exist_ok=True)
for label,command in [('START','launcher'),('Install','install'),('Quantum Paper','quantum_gui'),('Typed Links','typed_gui'),('Vault Map','vault_map'),('Startup Doctor','doctor')]:
    bat=f'''@echo off
setlocal
where py >nul 2>nul
if errorlevel 1 (
  python -I -B "%~dp0desktop\\start.py" {command}
) else (
  py -3 -I -B "%~dp0desktop\\start.py" {command}
)
if errorlevel 1 (
  echo This tool needs Python 3.10 or newer with Tk. See README.md.
  pause
)
'''
    (dest/(label+'.bat')).write_bytes(bat.replace('\n','\r\n').encode())
shutil.copytree(here/'Guides',dest/'Guides',dirs_exist_ok=True)
shutil.copyfile(repo/'plugins/semantic-ai-launcher/README.md',dest/'Guides/Semantic AI.md')
shutil.copyfile(repo/'docs/api_suite/specs/API16_AND_SAPI08_SPEC.md',dest/'Guides'/'API methods.md')
shutil.copyfile(repo/'docs/MIND_MAP_ONTOLOGY.md',dest/'Guides'/'Ontology.md')

actions=dest/'tools/file-actions'
shutil.copytree(repo/'tools/file-actions',actions,ignore=shutil.ignore_patterns('test_*','__pycache__'),dirs_exist_ok=True)
for folder in (desktop,actions):
    shutil.copyfile(repo/'apps/dashboard/tools/folder_snapshot.py',folder/'folder_snapshot.py')
(dest/'File Actions.bat').write_bytes((actions/'File Actions.bat').read_bytes().replace(b'%~dp0shell.py',b'%~dp0tools\\file-actions\\shell.py'))
