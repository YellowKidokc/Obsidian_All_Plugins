"""Build a private, offline reading copy from vault records. Never overwrite edits."""
from collections import Counter, defaultdict
import json
from pathlib import Path
import re
from jobs import safe, manuscript, sha, load

TYPES = {
    'Idea': 'A proposal the author wants the reader to consider.',
    'Fact': 'A statement presented as factual. Check its source before relying on it.',
    'Term': 'A word or phrase whose precise meaning matters to the argument.',
    'Decision': 'A choice that affects how the argument proceeds.',
    'Question': 'An issue the reader can investigate or challenge.',
    'Task': 'Work the author or reviewer still needs to do.',
    'Insight': 'An interpretation that connects parts of the argument.',
    'Source': 'A reference to consult when checking the claim.',
    'Quote': 'Wording to check against the original source.',
    'Person': 'Someone mentioned in connection with this argument.',
    'Claim': 'A proposition that needs reasons or evidence.',
    'Evidence': 'A proposed reason to accept a claim. Check its strength and independence.',
    'Definition': 'The meaning assigned to a term in this context.',
    'Objection': 'A challenge that the argument needs to answer.'
}

def plain(value):
    return re.sub(r'([\\`*_{}\[\]<>|$#%~])',r'\\\1',' '.join(str(value or '').split()))

def fence(value):
    ticks='`'*max([3]+[len(x)+1 for x in re.findall(r'`+',value)])
    return ticks+'text\n'+value+'\n'+ticks

def parse(raw):
    block=re.findall(r'%%--- SEMANTIC TAGS ---%%(.*?)%%--- END SEMANTIC TAGS ---%%', raw, re.S)
    if len(block)>1:raise ValueError('More than one semantic block')
    rows=[]
    if block:
        for match in re.finditer(r'%%tag::(.*?)%%',block[0],re.S):
            row=re.fullmatch(r'(.+?)::([^:]+)::"(.*)"::([^:]*)(?:::@(.*))?',match[1],re.S)
            if not row:raise ValueError('Unrecognized tag. Original left untouched.')
            kind,uid,label,parent,topics=row.groups()
            rows.append(dict(kind=kind,uid=uid,label=label,parent=parent,topics=topics,raw=match[0]))
        if len(rows)!=block[0].count('%%tag::'):raise ValueError('Incomplete tag')
    return rows

def paper_results(root,p,body):
    key=sha(json.dumps({p.relative_to(root).as_posix():body},sort_keys=True))
    found={}
    for receipt in sorted((p.parent/'02_API').glob('API_*__*/receipt.json'),key=lambda r:r.stat().st_mtime):
        if not receipt.resolve().is_relative_to(root) or receipt.is_symlink():continue
        record=load(receipt)
        if record.get('source_hash')!=key:continue
        slot=record['slot']
        if not re.fullmatch(r'API_\d\d_[A-Z0-9_]+',slot):continue
        file=receipt.parent/('graph.json' if slot.startswith('API_15_') else 'machine.json')
        output=receipt.parent/record['output']
        if not file.is_file() or not output.is_file() or file.is_symlink() or output.resolve().parent!=receipt.parent:continue
        value=file.read_text(encoding='utf8')
        if sha(value)!=record['result_hash']:continue
        obj=json.loads(value)
        report=obj.get('report') or obj.get('inversion') or ''
        if not isinstance(report,str):report=json.dumps(report,ensure_ascii=False)
        found[slot]=(output.relative_to(root).as_posix(),report,obj.get('sources',[]))
    return found

def build(root,name):
    p=safe(root,name)
    raw=p.read_bytes().decode('utf-8-sig')
    body=manuscript(p)
    tags=parse(raw)
    reports=paper_results(root,p,body)
    labels={r['uid']:r['label'] for r in tags}
    grouped=defaultdict(list)
    footnotes=[]
    # Keep identity fields out of a second note's front matter.
    article=re.sub(r'\A---\r?\n.*?\r?\n---(?:\r?\n|$)','',body,count=1,flags=re.S)
    lines=article.splitlines()
    searchable=[]
    code=None
    for i,line in enumerate(lines):
        marker=re.match(r'^\s*(`{3,}|~{3,})',line)
        if marker:
            if code is None:code=marker[1][0]
            elif marker[1][0]==code:code=None
            continue
        if code or not line.strip() or re.match(r'^\s*(?:#|\||>|!|\[\^|\$\$|%%|<)',line):continue
        searchable.append((i,line))
    notes=defaultdict(list)
    refs=Counter()
    for no,row in enumerate(tags,1):
        kind,label,parent,topics=(row[k] for k in ('kind','label','parent','topics'))
        key=f'sem-{no:03d}'
        ref='[^'+key+']'
        if ref in article:raise ValueError('An existing footnote uses '+key)
        hits=[]
        if len(label.strip())>=4:
            phrase=re.compile(r'(?<!\w)'+re.escape(label.strip())+r'(?!\w)',re.I)
            hits=[i for i,line in searchable for _ in phrase.finditer(line)]
        if len(hits)==1:notes[hits[0]].append(ref)
        grouped[kind].append('- '+plain(label)+ref+('' if len(hits)==1 else ' · index only'))
        explanation=TYPES.get(kind,'A classification proposed for this passage.')
        if parent and parent!='null':
            explanation+=' This belongs under “'+plain(labels.get(parent,parent))+'”.'
        if topics:explanation+=' Topics include '+plain(', '.join(topics.split(',')))+'.'
        footnotes.append(ref+': **'+plain(kind)+'** · '+plain(label)+' — '+explanation+' ID `'+plain(row['uid'])+'`.')
        refs[kind]+=1
    for i,markers in notes.items():lines[i]=lines[i].rstrip()+''.join(markers)
    count=sum(map(len,notes.values()))
    out=['# '+plain(p.stem.replace('_',' '))+' · Annotated copy','',
         '> [!info] Private research copy · unreviewed',
         '> [[%s|Original manuscript]] · %d tags · %d direct matches · %d paper reports'%(name,len(tags),count,len(reports)),
         '> Only unique literal matches receive markers in the article. Other labels appear in the index. Assigning a tag does not verify a claim.',
         '', '[[#Classification index]] · [[#Paper reports]] · [[#Ontology]] · [[#Copy tags and footnotes]]','',
         *lines,'','## Classification index','']
    for kind,items in grouped.items():
        out.extend(['### '+plain(kind)+' · '+str(refs[kind]),'',*items,''])
    out.extend(['## Paper reports',''])
    if not reports:out.append('No completed results matched this edition.')
    for slot,(path,report,sources) in sorted(reports.items()):
        title=slot.replace('_',' ')
        out.extend(['### '+title,'','[['+path+'|Open full report]] · '+str(len(sources))+' source entries',''])
        if report:
            out.extend(['> [!abstract]- Read '+title,'> '+fence(report).replace('\n','\n> '),''])
    out.extend(['## Ontology',''])
    if '<!--ontology:v1 ' in raw or '%%--- ONTOLOGY TAGS ---%%' in raw:
        from ontology import read
        objects=read(p)['tags']
        titles={t['uuid']:t['label'] for t in objects}
        for t in objects:
            m=t.get('metadata',{})
            out.extend(['### '+plain(t['label']),'',plain(m.get('plain')), '',
                        'Orders '+plain(', '.join(map(str,m.get('orders',[]))) or 'unknown')+' · '+plain(m.get('status')),''])
            if m.get('quote'):out.extend(['> '+plain(m['quote']),''])
            for e in m.get('edges',[]):
                out.append('- '+plain(e.get('predicate','').replace('_',' '))+' → '+plain(titles.get(e.get('to'),e.get('to')))+' — '+plain(e.get('reason')))
            out.append('')
    else:out.extend(['No attached Ontology result for this edition.',''])
    out.extend(['## Copy tags and footnotes','',
                'Copy the block below for the original tag lines and matching Markdown footnote definitions. Use source mode to copy the article with its reference markers.',''])
    if tags:
        block='%%--- SEMANTIC TAGS ---%%\n'+'\n'.join(r['raw'] for r in tags)+'\n%%--- END SEMANTIC TAGS ---%%'
        out.extend([fence(block+'\n\n'+'\n'.join(footnotes)),'','## Footnotes','',*footnotes])
    text='\n'.join(out)+'\n'
    dest=safe(root,p.parent/'02_API'/'Reading Copies')
    dest.mkdir(parents=True,exist_ok=True)
    outpath=dest/(p.stem+' - Annotated.md')
    if raw!=p.read_bytes().decode('utf-8-sig'):raise ValueError('Source changed. Rebuild the copy.')
    def sealed(content):
        return '<!-- reading-copy '+sha(content)+' -->\n'+content
    if outpath.is_symlink():raise ValueError('Linked destination')
    if outpath.exists():
        prior=outpath.read_text(encoding='utf8')
        if prior!=sealed(prior.partition('\n')[2]):
            outpath=dest/(p.stem+' - Annotated '+sha(text)[:12]+'.md')
    if outpath.is_symlink():raise ValueError('Linked destination')
    if outpath.exists() and outpath.read_text(encoding='utf8')!=sealed(text):
        prior=outpath.read_text(encoding='utf8')
        if prior!=sealed(prior.partition('\n')[2]):raise ValueError('Edited copy preserved')
        temp=outpath.with_suffix('.md.tmp')
        with temp.open('x',encoding='utf8',newline='\n') as handle:handle.write(sealed(text))
        temp.replace(outpath)
    elif not outpath.exists():
        with outpath.open('x',encoding='utf8',newline='\n') as handle:handle.write(sealed(text))
    print(f'{len(tags)} tags, {count} direct matches, {len(reports)} reports · {outpath.relative_to(root)}',flush=True)
    return outpath
