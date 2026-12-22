"""Local reports and a single proposal-based mover."""
from collections import defaultdict, Counter
from dataclasses import dataclass, asdict
from datetime import datetime
from itertools import combinations
from pathlib import Path, PureWindowsPath
import csv, json, os, re, stat, sys, time, zipfile
import rules
from fingerprint import content_hash, text_fingerprint, jaccard, normalized_name

HOME = Path(__file__).resolve().parent
if not (HOME/'folder_snapshot.py').exists():
    sys.path.insert(0, str(HOME.parents[1]/'apps/dashboard/tools'))
from folder_snapshot import capture, render

TOOLS = {
    'snapshot': ('Folder snapshot','Explore a collapsible tree with file counts and sizes.'),
    'inventory': ('Inventory','List paths, sizes, dates and filename warnings.'),
    'health': ('Folder health','Find empty files, long paths, junk names and files over 100 MiB.'),
    'duplicates': ('Find duplicates','Compare exact bytes, similar names and up to 200 short text files.'),
    'compare': ('Compare folders','Compare relative paths and SHA-256 contents against a second folder.'),
    'watch': ('Watch changes','Check names, dates and sizes every 10 seconds until you stop.'),
    'backup': ('ZIP backup','Archive matching content and check every ZIP entry. System folders are skipped.'),
    'links': ('Note links','Find unresolved or ambiguous wiki links, unreferenced notes and repeated IDs.'),
    'tags': ('Tag index','List inline hashtags and their notes.'),
    'coverage': ('API coverage','Count saved Paper and Series receipts in existing run folders. No API calls.'),
    'rename': ('Series rename','Preview David’s naming rules in place. Edit rename_rules.json to tune them.'),
    'replace': ('Custom rename','Replace text in filenames in place. Leave Find blank to add a prefix.'),
    'sort': ('Sort by topic','Suggest destinations using local FIS keyword and extension rules.'),
    'extension': ('Sort by type','Group by file extension, preserving original subfolders.'),
    'flatten': ('Flatten folders','Turn subfolder names into filename prefixes separated by __.'),
    'move': ('Move matching','Route matching files to the output folder, keeping relative paths.'),
    'quarantine': ('Set copies aside','Keep one file per SHA-256 group. Review extra copies for relocation.')
}
PLAN = set(list(TOOLS)[10:])
SKIP = {'.git','.obsidian','.trash','.venv','node_modules','__pycache__','$recycle.bin','system volume information'}
TEXT = {'.md','.txt','.rst','.markdown'}
CONFIG = json.loads((HOME/'rename_rules.json').read_text(encoding='utf8'))

def clean_path(p):
    p = Path(os.path.abspath(p))
    for item in [*reversed(p.parents),p]:
        try:
            s = item.lstat()
        except FileNotFoundError:
            break
        if stat.S_ISLNK(s.st_mode) or getattr(s,'st_file_attributes',0) & 0x400:
            raise ValueError(f'Link or reparse point blocked: {item}')
    return p

def digest(p):
    clean_path(p)
    value = content_hash(p)
    if not value:
        raise OSError(f'Unable to verify {p}')
    return value

def scan_folder(root):
    if not root.is_dir() or root.name.lower() in SKIP:
        raise ValueError(f'Choose a content folder: {root}')
    snap = capture([root], exclude=lambda p: p.name.lower() in SKIP or p.name.lower().startswith('.env'))
    files, warnings, folders = {}, [], []
    stack = snap['roots'][:]
    while stack:
        n = stack.pop()
        p = Path(n['path'])
        if n['kind']=='file':
            files[p] = (n['bytes'], n['modified_ns'])
        elif n['kind']=='boundary':
            warnings.append(('Skipped',str(p),n['reason']))
        else:
            folders.append(p)
            warnings.extend(('Error',e['path'],e['error']) for e in n['errors'])
            stack.extend(reversed(n['children']))
    return files, warnings, folders, snap

def sample(p, limit=4096):
    if p.suffix.lower() not in TEXT:
        return ''
    with clean_path(p).open('rb') as f:
        return f.read(limit).decode('utf-8-sig','replace')

def suggest(p, relative):
    text = sample(p)
    title = next((s.lstrip('# ').strip() for s in text.splitlines() if s.startswith('# ')), '')
    name, head, body, folder = map(rules._clean,(p.stem,title,text,str(relative.parent)))
    d = rules._match(CONFIG['domains'],name,head,body,folder)
    t = rules._match(CONFIG['types'],name,head,'')
    s = rules._match(CONFIG['status'],name,head,'')
    when = p.stat().st_mtime
    status = s[0] if s else ('AR' if time.time()-when > CONFIG['archive_after_days']*86400 else CONFIG['status_fallback'])
    words, why = rules._words(p.stem,title,CONFIG)
    prefix = (d[0] if d else CONFIG['domain_fallback'])+'__'+(t[0] if t else CONFIG['type_fallback'])+'__'
    end = datetime.fromtimestamp(when).strftime('__%Y%m%d__')+status+p.suffix
    return prefix+words[:CONFIG['max_length']-len(prefix+end)]+end, ', '.join([v[1] for v in (d,t,s) if v]+why) or 'Fallback rules'

def audit(files, root, tags):
    names, ids, inbound = defaultdict(set), defaultdict(list), set()
    for p in files:
        rel = p.relative_to(root)
        for k in (p.name,rel.as_posix()):
            names[k.casefold()].add(p)
            if p.suffix.lower()=='.md':
                names[k[:-3].casefold()].add(p)
    notes = [p for p in files if p.suffix.lower()=='.md']
    for p in notes:
        rel = p.relative_to(root)
        if files[p][0]>8*1024**2:
            yield 'Skipped >8 MiB',rel,''
            continue
        body = re.sub(r'(?ms)^```.*?^```[^\n]*','',sample(p,8*1024**2))
        if tags:
            for tag in sorted(set(re.findall(r'(?<!\S)#([\w/-]+)',body))):
                yield '#'+tag,rel,''
            continue
        if body.startswith('---'):
            m = re.search(r'(?m)^id:\s*([^\n]+)',body.split('---',2)[1])
            if m: ids[m[1].strip(" '\"")].append(rel)
        for link in re.findall(r'\[\[([^\]\n]+)\]\]',body):
            key = re.split('[#|]',link)[0].strip().casefold()
            if not key: continue
            hits = names.get(key,set())
            if len(hits)!=1:
                yield 'Ambiguous' if hits else 'Missing',rel,link
            else:
                inbound.update(hits-{p})
    if not tags:
        for key,paths in ids.items():
            if len(paths)>1:
                for path in paths: yield 'Repeated ID',path,key
        for p in notes:
            if p not in inbound: yield 'No inbound link',p.relative_to(root),''

@dataclass(frozen=True)
class Move:
    source: str
    target: str
    sha256: str
    reason: str
    keeper: str = ''

def validate(m):
    src, dst = map(clean_path,(m.source,m.target))
    if not src.is_file() or digest(src)!=m.sha256 or (m.keeper and digest(Path(m.keeper))!=m.sha256):
        raise ValueError(f'File changed since preview: {src}')
    if os.path.lexists(dst):
        raise FileExistsError(str(dst))
    base = next(p for p in dst.parents if p.exists())
    if src.stat().st_dev!=base.stat().st_dev:
        raise ValueError('Moves require the same volume. Choose a closer output folder.')
    return src,dst

def apply_reviewed(selected, run):
    """Only called after user approval. Never read instructions from a report."""
    for m in selected: validate(m)
    with clean_path(run/'journal.jsonl').open('x',encoding='utf8') as log:
        for m in selected:
            src,dst = validate(m)
            dst.parent.mkdir(parents=True,exist_ok=True)
            clean_path(dst)
            def record(state):
                log.write(json.dumps(dict(state=state,**asdict(m)))+'\n')
                log.flush()
                os.fsync(log.fileno())
            record('pending')
            if os.name=='nt':
                os.rename(src,dst)  # Windows refuses an existing target
            else:
                os.link(src,dst,follow_symlinks=False)
                if not src.samefile(dst) or digest(dst)!=m.sha256:
                    raise ValueError('Source changed during move. Check journal.')
                src.unlink()
            record('done')
    return [Move(m.target,m.source,m.sha256,'Undo') for m in reversed(selected)]

def write_rows(path,rows,mode='w'):
    with path.open(mode,encoding='utf-8-sig',newline='') as fh:
        w=csv.writer(fh)
        if mode=='w': w.writerow(('Finding','Path','Details or destination'))
        for row in rows:
            w.writerow(["'"+str(s) if str(s).lstrip().startswith(('=','+','-','@')) else str(s) for s in row])

def new_run(out,key):
    path=clean_path(out/(datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'-'+key))
    path.mkdir(parents=True)
    return path

def sheet(run,rows,moves):
    write_rows(run/'report.csv',rows)
    if moves:
        (run/'proposal.json').write_text(json.dumps([asdict(m) for m in moves],indent=2),encoding='utf8')
        write_rows(run/'proposal.csv',[(m.reason,m.source,m.target) for m in moves])
    return run,rows,moves

def run_action(key,source,output='',pattern='*',other='',find='',replacement='',stop=None,notify=lambda s:None):
    if not str(source).strip(): raise ValueError('Choose an input folder.')
    root = clean_path(source)
    out = clean_path(output or root.parent/(root.name+' - Results'))
    if out.is_relative_to(root) or out.is_relative_to(HOME):
        raise ValueError('Choose output outside the input and tool folders.')
    if key in PLAN and any(piece.lower() in SKIP for piece in root.parts):
        raise ValueError('System and application folders are protected.')
    if key in PLAN and (HOME.is_relative_to(root) or root.is_relative_to(HOME) or not root.name):
        raise ValueError('Choose a content folder outside the tool installation.')
    if key in PLAN and os.name=='nt':
        for env in ('SystemRoot','ProgramFiles','ProgramFiles(x86)','ProgramData'):
            if os.getenv(env) and root.is_relative_to(Path(os.environ[env])):
                raise ValueError('Choose a content folder outside system locations.')
    if key=='compare':
        if not other: raise ValueError('Choose a comparison folder.')
        ref = clean_path(other)
        if out.is_relative_to(ref): raise ValueError('Output must be outside both folders.')
    if key=='replace' and (not (find or replacement) or re.search(r'[<>:"/\\|?*\x00-\x1f]',replacement)):
        raise ValueError('Enter a valid filename change.')
    patterns = [s.strip() for s in pattern.split(';') if s.strip()] or ['*']
    def collect(path):
        files,issues,folders,snap=scan_folder(path)
        files={p:v for p,v in files.items() if rules.matches({'match':patterns},p)}
        return files,issues,folders,snap
    files,rows,folders,snap=collect(root)
    if key=='snapshot':
        snap['parameters']['excluded_names']=sorted(SKIP)+['.env*']
    if key in PLAN|{'backup'} and not snap['complete']:
        raise ValueError('Incomplete scan. Run Folder health first.')
    run=new_run(out,key)
    notify(f'{len(files):,} files  ·  {run}')
    moves=[]
    def propose(p,dst,reason,keeper=None):
        if p==dst: return
        rel=dst.relative_to(root if key in ('rename','replace') else run/'Files')
        if any(part in ('.','..') or part.endswith((' ','.')) or PureWindowsPath(part).is_reserved()
               or re.search(r'[<>:"/\\|?*\x00-\x1f]',part) for part in rel.parts):
            rows.append(('Invalid name',p,dst))
            return
        if os.path.lexists(dst):
            rows.append(('Occupied',p,dst))
            return
        moves.append(Move(str(p),str(dst),digest(p),reason,str(keeper or '')))
    if key=='snapshot':
        (run/'tree.html').write_text(render(snap),encoding='utf8')
        (run/'tree.json').write_text(json.dumps(snap),encoding='utf8')
        n=snap['roots'][0]
        rows.append(('Tree',root,f"{n['files']:,} files, {n['folders']:,} subfolders, {n['bytes']:,} bytes"))
    elif key in ('inventory','health'):
        for p,(size,stamp) in files.items():
            flags=rules.flag_file(p,size)
            if len(str(p))>=240: flags.append('LONG PATH')
            if size>=100*1024**2: flags.append('LARGE')
            if flags or key=='inventory':
                rows.append((', '.join(flags) or 'File',p.relative_to(root),f'{size} bytes  ·  {datetime.fromtimestamp(stamp/1e9)}'))
    elif key in ('duplicates','quarantine'):
        sizes=Counter(v[0] for v in files.values())
        hashes,names=defaultdict(list),defaultdict(list)
        for p,(size,_) in files.items():
            if sizes[size]>1: hashes[digest(p)].append(p)
            names[normalized_name(p.name)].append(p)
        for group in hashes.values():
            group.sort(key=lambda p:('archive' in str(p.relative_to(root)).lower(),len(p.parts),-files[p][1],str(p)))
            for p in group[1:]:
                if key=='quarantine': propose(p,run/'Files'/p.relative_to(root),'Keep '+str(group[0]),group[0])
                else: rows.append(('Exact copy',p,group[0]))
        if key=='duplicates':
            for name,group in names.items():
                if name: rows.extend(('Similar name',p,group[0]) for p in group[1:])
            docs=[p for p,(size,_) in files.items() if size<=2*1024**2 and p.suffix.lower() in TEXT]
            if len(docs)>200: rows.append(('Sample',root,'First 200 eligible text files only'))
            prints={p:text_fingerprint(p) for p in docs[:200]}
            for a,b in combinations(prints,2):
                score=jaccard(prints[a],prints[b])
                if score>=.88: rows.append((f'Text {score:.0%}',a,b))
    elif key in ('links','tags'):
        rows.extend(audit(files,root,key=='tags'))
    elif key=='coverage':
        for p in folders:
            if p.name not in ('02_API','30_API_RUNS'): continue
            prefix,count=('API_',16) if p.name=='02_API' else ('SAPI_',8)
            missing=[f'{i:02d}' for i in range(1,count+1) if not any(f.parent.parent==p and f.name=='receipt.json' and f.parent.name.startswith(f'{prefix}{i:02d}_') for f in files)]
            rows.append((f'{count-len(missing)}/{count}',p,'Missing '+', '.join(missing) if missing else 'All receipts present'))
    elif key=='backup':
        archive=run/'content.zip'
        with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED) as z:
            for p in files: z.write(clean_path(p),p.relative_to(root))
        with zipfile.ZipFile(archive) as z:
            if z.testzip() is not None: raise ValueError('ZIP verification failed')
        rows.append(('CRC checked',archive,f'{len(files)} entries'))
    elif key in ('compare','watch'):
        before=files
        while True:
            if key=='watch':
                write_rows(run/'report.csv',rows)
                if stop is None or stop.wait(10): break
                ref=root
            after,issues,_,_=collect(ref)
            rows.extend(issues)
            for rel in sorted({p.relative_to(root) for p in before}|{p.relative_to(ref) for p in after}):
                a,b=root/rel,ref/rel
                if a not in before: change='Added'
                elif b not in after: change='Absent in second'
                elif (before[a]!=after[b] if key=='watch' else digest(a)!=digest(b)): change='Changed'
                else: continue
                rows.append((change,rel,datetime.now().isoformat(timespec='seconds')))
            if key=='compare': break
            before=after
            notify(f'Watching  ·  {len(rows)} findings  ·  {run}')
    elif key in PLAN:
        for p in files:
            rel=p.relative_to(root)
            base=run/'Files'
            reason=TOOLS[key][0]
            if key=='rename':
                if rules.NAMED.match(p.stem): continue
                name,reason=suggest(p,rel)
                dst=p.with_name(name)
            elif key=='replace':
                stem=p.stem.replace(find,replacement) if find else replacement+p.stem
                if not stem: raise ValueError('Change would remove an entire filename.')
                dst=p.with_name(stem+p.suffix)
            elif key=='flatten': dst=base/rules.flat_name(str(rel))
            elif key=='extension': dst=base/(p.suffix[1:].lower() or 'No extension')/rel
            elif key=='sort':
                words=rules._clean(p.stem+' '+sample(p)).split()
                hit=rules.classify_by_keywords([{'keyword':s} for s in words],p.suffix)
                dst=base/hit['domain']/rel
                reason=hit['domain']+' '+', '.join(hit['matched'])
            else: dst=base/rel
            propose(p,dst,reason)
    else: raise ValueError(key)
    counts=Counter(m.target.casefold() for m in moves)
    rows.extend(('Collision',m.source,m.target) for m in moves if counts[m.target.casefold()]>1)
    moves=[m for m in moves if counts[m.target.casefold()]==1]
    return sheet(run,rows,moves)
