from common import *
import uuid

def log(entry):
    STORE.mkdir(parents=True,exist_ok=True)
    with (STORE/'vault-changes.jsonl').open('a',encoding='utf8') as f:
        f.write(json.dumps(dict(entry,time=stamp()))+'\n');f.flush();os.fsync(f.fileno())

def change(path,kind,confirm=approve,undo=None):
    path=Path(path).absolute()
    if not (path/'.obsidian').is_dir() or linked(path) or linked(path/'.obsidian'):raise ValueError('Select an existing vault, not an ordinary folder or link.')
    if path.name.startswith('..'):raise ValueError('Multiple leading dots require manual review.')
    closed()
    cfg=APP/'obsidian.json'
    original=cfg.read_bytes() if cfg.exists() else None
    conf=read(cfg) if original is not None else {'vaults':{}}
    registry=conf['vaults']
    matches={k:v for k,v in registry.items() if Path(v['path']).resolve()==path.resolve()}
    if any(v.get('open') for v in matches.values()):raise ValueError('Vault is marked open in Obsidian.')
    dest=path
    if kind=='dot':
        dest=path.with_name(path.name[1:] if path.name.startswith('.') else '.'+path.name)
        if dest.exists() or dest.is_symlink():raise ValueError('Destination already exists')
        action=f'Rename vault\n{path}\n→ {dest}\nUpdate registered paths in {cfg} if present.'
        for k in matches:registry[k]['path']=str(dest)
    elif kind=='list':
        if original is None:raise ValueError('No Obsidian registry')
        action=('Remove from' if matches else 'Add to')+' Obsidian list\n'+str(path)+'\n'+str(cfg)
        if matches:
            for k in matches:del registry[k]
        else:registry[uuid.uuid4().hex[:16]]={'path':str(path),'ts':int(time.time()*1000)}
    else:raise ValueError('Unknown action')
    if undo:
        if undo['after']!=original_digest(original):raise ValueError('Registry changed since action. Review manually.')
        action='Undo last action\n'+action
    if not confirm(action):return
    closed()
    if original!=(cfg.read_bytes() if cfg.exists() else None):raise ValueError('Registry changed')
    update=kind=='list' or bool(matches)
    backup=cfg.with_name('obsidian.'+stamp()+'.bak')
    payload=(Path(undo['backup']).read_bytes() if undo and undo['backup'] else json.dumps(conf).encode()) if update else original
    if undo and undo['backup'] and original_digest(payload)!=undo.get('before'):
        raise ValueError('Backup changed. No undo performed.')
    record=dict(before=original_digest(original),src=str(path),dst=str(dest),kind=kind,backup=str(backup) if update else None,after=original_digest(payload),undo=bool(undo))
    if update:shutil.copy2(cfg,backup)
    log(dict(record,state='planned'))
    if kind=='dot':path.rename(dest)
    try:
        if update:
            tmp=cfg.with_name('pending-'+stamp());tmp.write_bytes(payload);tmp.replace(cfg)
    except Exception:
        if kind=='dot':dest.rename(path)
        raise
    log(dict(record,state='done'))
    return record

def original_digest(b):
    import hashlib
    return hashlib.sha256(b).hexdigest() if b is not None else None

def revert():
    for entry in reversed((STORE/'vault-changes.jsonl').read_text(encoding='utf8').splitlines()):
        item=json.loads(entry)
        if item['state']=='done':
            if item['undo']:raise ValueError('Latest change already undone.')
            return change(item['dst'],item['kind'],undo=item)

def folder_stats(vault):
    if not (HOME/'folder_snapshot.py').exists():
        sys.path.insert(0,str(HOME.parents[2]/'apps/dashboard/tools'))
    from folder_snapshot import capture
    tree=capture([vault],include_system=True)
    data=dict(folders={},links=[],errors=[])
    def visit(node):
        if node['kind']=='boundary':
            data['links'].append(node['path'])
            return 0
        modified=node.get('modified_ns',0)/1e9
        if node['kind']=='folder':
            data['errors'].extend(e['error'] for e in node['errors'])
            for child in node['children']:
                modified=max(modified,visit(child))
            data['folders'][node['path']]=dict(count=node['files'],bytes=node['bytes'],modified=modified)
        return modified
    visit(tree['roots'][0])
    return data

def snapshot(roots):
    data={}
    for root in roots:
        root=Path(root).absolute()
        if (root/'.obsidian').is_dir():candidates=[root]
        else:candidates=[p for p in root.iterdir() if p.is_dir() and not linked(p) and (p/'.obsidian').is_dir()]
        for vault in candidates:
            if str(vault) not in data:
                data[str(vault)]=folder_stats(vault)
    if not data:raise ValueError('No initialized vaults under the selected roots.')
    STORE.mkdir(exist_ok=True,parents=True)
    target=STORE/('Map-'+stamp())
    target.with_suffix('.json').write_text(json.dumps(data,indent=2),encoding='utf8')
    doc=['<!doctype html><meta charset=utf-8><style>'+CSS+'</style><h1>Vault map</h1>']
    for v,item in data.items():
        doc.append('<details open><summary>'+html.escape(v)+'</summary>')
        for path,s in sorted(item['folders'].items()):
            doc.append(f'<p><a href="{Path(path).as_uri()}">{html.escape(path)}</a> · {size(s["bytes"])} · {dt(s["modified"])}</p>')
        doc.append('</details>')
    target.with_suffix('.html').write_text(''.join(doc),encoding='utf8')
    return data

def main():
    w=window('Vault map')
    label(w,'Choose a vault or a parent folder. Only folders with .obsidian qualify. Check the square beside a vault to change its dot prefix.')
    roots=[];bar=frame(w);actions=frame(w);status=label(w,str(NAS)+'  •  default when no folders are selected')
    tree=table(w,('Size','Files','Last changed','Change'))
    tree.heading('#0',text='☑ Hidden    /    Folder')
    current={}
    def add():
        d=filedialog.askdirectory()
        if d:roots.append(d);status.config(text='  •  '.join(roots))
    def show(data,previous=None):
        current.clear();current.update(data)
        tree.delete(*tree.get_children())
        for vault,obj in data.items():
            for path,q in sorted(obj['folders'].items(),key=lambda pair:len(Path(pair[0]).parts)):
                first=path==vault
                old=(previous or {}).get(vault,{}).get('folders',{}).get(path,{})
                delta=q['bytes']-old.get('bytes',0)
                tree.insert('' if first else str(Path(path).parent),'end',iid=path,
                    text=(('☑  ' if Path(vault).name.startswith('.') else '☐  ')+vault if first else Path(path).name),
                    values=(size(q['bytes']),q['count'],dt(q['modified']),size(delta) if old else 'New' if previous else ''))
        status.config(text=f'{len(data)} vaults • snapshots saved in {STORE}')
    def refresh():
        status.config(text='Scanning folders…');chosen=roots[:] or [NAS]
        background(w,lambda:snapshot(chosen),show)
    def compare():
        p=filedialog.askopenfilename(initialdir=STORE,filetypes=[('Snapshots','*.json')])
        if p:show(dict(current),read(Path(p)))
    def selected():
        if not tree.selection():raise ValueError('Select a folder')
        return Path(tree.selection()[0])
    def obs():
        path=selected()
        root=next(Path(v) for v in current if path.is_relative_to(Path(v)))
        webbrowser.open('obsidian://open?vault='+quote(root.name)+'&file='+quote(path.relative_to(root).as_posix()))
    def click(event):
        key=tree.identify_row(event.y)
        if key in current and tree.identify_element(event.x,event.y).endswith('text') and event.x<57:
            if change(key,'dot'):refresh()
    tree.bind('<ButtonRelease-1>',lambda e:guard(lambda:click(e))())
    tree.bind('<Double-1>',lambda e:guard(lambda:open_path(selected()))())
    btn(bar,'Add root',add);btn(bar,'Save snapshot',refresh);btn(bar,'Compare to earlier',compare);btn(bar,'Snapshots',lambda:open_path(STORE))
    btn(actions,'Explorer',lambda:open_path(selected()));btn(actions,'Obsidian',obs)
    btn(actions,'Toggle dot',lambda:change(selected(),'dot') and refresh())
    btn(actions,'Add / remove from list',lambda:change(selected(),'list') and refresh())
    btn(actions,'Undo last',lambda:revert() and refresh())
    w.mainloop()
if __name__=='__main__':main()
