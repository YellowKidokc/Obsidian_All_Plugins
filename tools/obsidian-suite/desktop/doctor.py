from common import *
import re
from collections import Counter

def cli(root,*args):
    if not running():raise RuntimeError('Obsidian is closed. No CLI request sent.')
    binary=shutil.which('obsidian')
    if not binary:raise RuntimeError('Enable CLI in Settings → General.')
    actual=command(binary,'vault','info=path')
    if os.path.normcase(str(root.resolve()))!=os.path.normcase(actual.strip().strip('"')):
        raise RuntimeError('Focus the requested vault first. CLI target unverified.')
    return command(binary,*args)

def version(v):return tuple(int(i) for i in re.findall(r'\d+',str(v))[:3])
def readable(fn):
    try:return str(fn())
    except Exception as ex:return 'Unavailable • '+str(ex)

def jsoncheck(p):
    if not p.exists():return 'missing'
    return readable(lambda:'valid JSON' if read(p) is not None else 'null')
def diagnose(root,nas=NAS):
    root=Path(root).absolute()
    cfg=root/'.obsidian'
    results=[]
    def add(name,value):results.append((name,str(value) or 'None found'))
    def listing(items):return '\n'.join(map(str,items))
    def proc():return listing(f'PID {p} • {s}' for p,s in running().items()) or 'Closed'
    add('Obsidian processes and response status',readable(proc))
    appver=readable(lambda:cli(root,'version'))
    def installer():
        if os.name!='nt':return 'Windows only'
        return command('powershell.exe','-NoProfile','-Command',r"""$a=@("$env:LOCALAPPDATA\Obsidian\Obsidian.exe","$env:ProgramFiles\Obsidian\Obsidian.exe",(Get-Process Obsidian -ErrorAction SilentlyContinue|Select-Object -First 1 -ExpandProperty Path));foreach($f in $a){if($f -and (Test-Path -LiteralPath $f)){(Get-Item -LiteralPath $f).VersionInfo.ProductVersion;break}}""") or 'Not located'
    inst=readable(installer)
    add('Installer and app version',f'Installer {inst} • app {appver}\nCLI requires 1.12.7+ and manual enablement.'+(' Update installer.' if version(inst) and version(inst)<(1,12,7) else ''))
    reg=APP/'obsidian.json'
    def vaults():
        return listing(str(v['path'])+(' • reachable' if Path(v['path']).is_dir() else ' • unavailable') for v in read(reg)['vaults'].values())
    add('Vault registry',jsoncheck(reg)+'\n'+readable(vaults))
    def network():
        if os.name!='nt' and str(nas).startswith('\\'):return 'Windows NAS path not tested here'
        start=time.perf_counter()
        with os.scandir(nas) as entries:next(entries,None)
        return f'{nas} reachable in {(time.perf_counter()-start)*1000:.0f} ms. Write permission hint: {os.access(nas,os.W_OK)}. No write probe.'
    add('NAS access and latency',readable(network))
    add('Vault settings',('Found .obsidian' if cfg.is_dir() else 'No .obsidian folder')+'\n'+listing(n+' • '+jsoncheck(cfg/n) for n in ['app.json','core-plugins.json','community-plugins.json']))
    found=[]
    def inspect(plugin):
        m=read(plugin/'manifest.json')
        if not isinstance(m,dict) or not all(m.get(k) for k in ['name','id','version','minAppVersion']):return 'Broken manifest'
        issues=[]
        if not (plugin/'main.js').is_file() or not (plugin/'main.js').stat().st_size:issues.append('missing or empty main.js')
        if plugin.name!=m['id']:issues.append('folder/ID mismatch')
        if appver.startswith('Unavailable'):issues.append('needs app '+m['minAppVersion']+' • version unverified')
        elif version(appver)<version(m['minAppVersion']):issues.append('requires '+m['minAppVersion'])
        return ', '.join(issues) or 'files present'
    if (cfg/'plugins').is_dir():
        for p in sorted((cfg/'plugins').iterdir()):
            if p.is_dir() and not linked(p):found.append(p.name+' • '+readable(lambda:inspect(p)))
    add('Community plugin integrity',listing(found))
    add('Restricted-mode test','Fix 2 disables community plugins only after approval. Fix 3 restores the last list or exits restricted mode.')
    data=scan(root); files=data['files']; folders=data['folders']
    top=sorted(((s['bytes'],p) for p,s in folders.items() if p!=str(root)),reverse=True)[:20]
    add('Largest folders and files • top 20 each',listing(f'{size(n)}  {p}' for n,p in top)+'\n\n'+listing(f'{size(n)}  {p}' for p,n,t in sorted(files,key=lambda f:-f[1])[:20]))
    counts=Counter((Path(p).relative_to(root).parts[0] if Path(p).parent!=root else '(top level)') for p,_,_ in files)
    add('Files by top folder',f'{len(files):,} total'+(' • above 50,000' if len(files)>50000 else '')+'\n'+listing(f'{k}: {v:,}' for k,v in counts.most_common())+'\n'+listing(data['errors']))
    add('Large documents and potential binary indexing load',listing(f'{size(n)}  {p}' for p,n,t in files if (n>50*1024**2 and Path(p).suffix.lower() in ('.md','.json','.canvas','.pdf','.mp4','.mov','.zip','.bin','.mkv','.wav'))))
    workspace=cfg/'workspace.json'
    add('Workspace',jsoncheck(workspace)+(' • '+size(workspace.stat().st_size)+(' • large' if workspace.stat().st_size>5*1024**2 else '') if workspace.is_file() else ''))
    add('Cache sizes',listing(n+' • '+readable(lambda:size(scan(APP/n)['folders'][str(APP/n)]['bytes'])) if (APP/n).is_dir() else n+' • absent' for n in ('Cache','GPUCache','IndexedDB')))
    add('Possible sync conflicts',listing(p for p,n,t in files if 'conflict' in Path(p).name.lower()))
    add('Symlinks and junctions skipped • check for loops',listing(data['links']))
    add('Long or Windows-incompatible paths',listing(p for p in list(folders)+[f[0] for f in files] if len(p)>260 or re.search(r'[<>:"|?*]|[. ]$|^(CON|PRN|NUL|AUX|COM[1-9]|LPT[1-9])(\.|$)',Path(p).name,re.I)))
    add('Free space',listing(str(p)+' • '+readable(lambda:size(shutil.disk_usage(p).free)) for p in [root]+(['C:/'] if os.name=='nt' else [])))
    add('Defender • report only',readable(lambda:command('powershell.exe','-NoProfile','-Command',"""Get-MpPreference | Select EnableControlledFolderAccess; Get-WinEvent -FilterHashtable @{LogName='Microsoft-Windows-Windows Defender/Operational';Id=1123,1124} -MaxEvents 10 -ErrorAction SilentlyContinue | Select TimeCreated,Message | Format-List""")) if os.name=='nt' else 'Windows only')
    add('Plugin errors in focused vault',readable(lambda:cli(root,'dev:errors'))+'\n'+readable(lambda:cli(root,'dev:console','level=error')))
    return results

def write_report(root,rows):
    STORE.mkdir(parents=True,exist_ok=True)
    base=STORE/('DOCTOR_REPORT_'+root.name+'_'+stamp())
    doc=['<!doctype html><meta charset=utf-8><style>'+CSS+'</style><h1>Startup doctor</h1>'+html.escape(str(root))]
    lines=[]
    for n,(title,value) in enumerate(rows,1):
        doc.append(f'<section><h2>{n}. {html.escape(title)}</h2><pre>{html.escape(value)}</pre></section>')
        lines.append(f'{n}. {title}\n{value}')
    for ext,data in [('html',''.join(doc)),('txt','\n\n'.join(lines))]:
        Path(str(base)+'.'+ext).write_text(data,encoding='utf8')
    return Path(str(base)+'.html')

def fix(root,n):
    cfg=root/'.obsidian'
    if not cfg.is_dir() or linked(cfg):raise ValueError('Select an initialized vault')
    if n==1:
        pids=running()
        if not pids or os.name!='nt':raise ValueError('No Windows Obsidian processes')
        if approve('End ALL listed Obsidian processes. Unsaved edits may be lost.\n'+str(pids)):
            if running().keys()!=pids.keys():raise ValueError('Process list changed. Run the scan again.')
            command('taskkill',*[arg for pid in pids for arg in ('/PID',str(pid))],'/F')
        return
    plugins=cfg/'community-plugins.json'
    if n in (2,3) and running():
        if approve(f'Change restricted mode in focused vault {root} to '+('ON' if n==2 else 'OFF')):
            messagebox.showinfo('CLI response',cli(root,'plugins:restrict','on' if n==2 else 'off'))
        return
    closed()
    if n in (2,3):
        if not plugins.is_file() or linked(plugins):raise ValueError('Missing community plugin list')
        backup=cfg/('community-plugins.'+stamp()+'.bak')
        latest=cfg/'suite-disabled.backup'
        if n==2 and latest.exists():raise ValueError('Restore the previous test before running another.')
        if n==3 and not latest.exists():raise ValueError('No offline test to restore')
        if n==3 and read(plugins)!=[]:raise ValueError('Plugin list changed. Restore manually.')
        if approve(f'{"Disable community plugins" if n==2 else "Restore saved list"}\n{plugins}\nBackup: {backup}'):
            closed();shutil.copy2(plugins,backup)
            if n==2:
                shutil.copy2(plugins,latest);plugins.write_text('[]')
            else:latest.replace(plugins)
        return
    if n==4:paths=[cfg/'workspace.json']
    elif n==5:paths=[APP/'Cache',APP/'GPUCache']
    else:raise ValueError('Unknown fix')
    plans=[(p,p.with_name(p.name+'.backup-'+stamp())) for p in paths if p.exists() and not linked(p)]
    if not plans:raise ValueError('No files to reset')
    if approve('Move to backups so Obsidian can regenerate these items. IndexedDB stays untouched.\n'+listing_plans(plans)):
        closed()
        for p,target in plans:p.rename(target)

def listing_plans(plans):return '\n'.join(str(a)+' → '+str(b) for a,b in plans)

def main():
    w=window('Startup doctor')
    label(w,'18 read-only checks. Only a numbered fix can change settings. Close Obsidian for offline recovery.')
    top=frame(w);status=label(w,'Select a test vault to start.');actions=frame(w)
    log=tk.Text(w,bg=PANEL,fg=INK,wrap='word',font=('Consolas',10),relief='flat',padx=14,pady=14)
    log.pack(fill='both',expand=True)
    state={}
    def start():
        p=filedialog.askdirectory()
        if not p:return
        state.clear();status.config(text='Scanning '+p)
        def done(val):
            rows,report=val;state.update(root=Path(p),report=report)
            status.config(text=str(report));log.delete('1.0','end')
            for i,(name,v) in enumerate(rows,1):log.insert('end',f'{i}. {name}\n{v}\n\n')
        def work():
            rows=diagnose(Path(p));return rows,write_report(Path(p),rows)
        background(w,work,done)
    btn(top,'Scan vault',start);btn(top,'Open dark report',lambda:open_path(state['report']))
    for n,title in enumerate(['End app','Disable plugins','Restore','Reset workspace','Reset caches'],1):
        btn(actions,f'{n}. {title}',lambda n=n:fix(state['root'],n))
    w.mainloop()
if __name__=='__main__':main()
