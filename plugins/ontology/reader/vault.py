"""Build a private, disposable Obsidian projection. Never modify manuscripts or a previous snapshot."""
import json
from collections import defaultdict
from pathlib import Path
try:
    import yaml
except ImportError:
    yaml=None
from gate import PREDICATES
from hashlib import sha256


def common(row):
    return {k:row[k] for k in ('id','revision','layer','promoted_by','promoted_date','review_state','visibility')}


def write_vault(graph, root, language='ontology-trace'):
    root = Path(root)
    root.mkdir(parents=True,exist_ok=False)
    seals = {}
    def emit(filename, properties, mode):
        data = dict(ontology_schema=1, **properties)
        # JSON literals are valid YAML scalars and keep dates and wikilinks as strings.
        front = '\n'.join((json.dumps(k) if k.startswith('@') else k)+': '+json.dumps(v,ensure_ascii=False) for k,v in data.items())
        if yaml is not None and yaml.safe_load(front) != data:
            raise ValueError('Invalid properties')
        seals[filename] = sha256(json.dumps(data,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
        body = properties['object'] if mode=='occurrence' else '```'+language+'\n'+mode+'\n```'
        text='---\n'+front+'\n---\n\n'+body+'\n'
        seals[filename]=dict(properties=seals[filename],file=sha256(text.encode()).hexdigest())
        (root/(filename+'.md')).write_text(text,encoding='utf-8')

    links = defaultdict(lambda:defaultdict(set))
    related = defaultdict(list)
    for e in graph['edges']:
        source, target = e['from'], e['to']
        if e['predicate'] not in PREDICATES:
            raise ValueError('Unknown relationship')
        field = e['predicate'] if e['layer']=='framework' else 'api_'+e['predicate']
        links[source][field].add('[[O-'+target+']]')
        related[source].append('[[L-'+e['id']+']]')
        emit('L-'+e['id'], dict(common(e), record='link', type=e['predicate'],
             **{'from':'[[O-'+source+']]', 'to':'[[O-'+target+']]'},
             justification=e['reason'], source=e['source'], operation=e['operation'],
             independence=e['independence'],interpretation=e['interpretation'],
             crossing=e['crossing'], crossing_reason=e['crossingReason'], flags=e['flags'],
             reviewer=e['promoted_by'], date=e['date'], status='accepted' if e['layer']=='framework' else 'proposed',
             run=e['run'], slot=e['slot']), 'link')
    for n in graph['nodes']:
        uid=n['id']
        sources=n['occurrences']
        occurrences=[]
        for s in sources:
            for i,use in enumerate(s["uses"]):
                key=sha256(json.dumps([uid,s["run"],i,use],sort_keys=True).encode()).hexdigest()
                occurrences.append('[[U-'+key+']]')
                emit('U-'+key,dict(record='occurrence',id=key,object='[[O-'+uid+']]',
                     role=use['role'],quote=use['quote'],run=s['run'],layer=n['layer'],
                     promoted_by=n['promoted_by'],promoted_date=n['promoted_date'],
                     revision=n['revision']), 'occurrence')
        props=dict(common(n),occurrences=occurrences,topics=n['topics'],
                   status_date=max((s['status_date'] for s in sources if s['status_date']),default=None),record='object',title=n['label'],kind=n['kind'],
                   classes=n['classes'], domains=n['domains'], orders=n['orders'],
                   order=next(iter(n['orders']),None),status=n['finding'],plain=n['plain'],term=n['term'],
                   runs=sorted({s['run'] for s in sources if s['run']}),
                   source=[s['source']['quote'] for s in sources if isinstance(s['source'],dict)],
                   papers=[s['source']['path'] for s in sources if isinstance(s['source'],dict)],
                   **{'@sig':[json.dumps(s['signature'],ensure_ascii=False) for s in sources if s['signature']]},
                   link_records=related[uid],**{'class':next(iter(n['classes']),None)})
        props.update({k:sorted(v) for k,v in links[uid].items()})
        emit('O-'+uid,props,'trace')
    for title,mode in [('Health','health'),('Promotion queue','queue'),('Run outcomes','runs')]:
        emit(title,dict(record='report',title=title),mode)
    (root/'ontology-snapshot.json').write_text(json.dumps(seals,sort_keys=True),encoding='utf-8')


def refresh_vault(graph,root, language='ontology-trace'):
    """Update generated files after a deliberate local rebuild. Preserve removed records off the active index."""
    import tempfile
    from datetime import datetime, timezone
    root = Path(root)
    index = root/'ontology-snapshot.json'
    if root.is_symlink() or index.is_symlink() or not index.is_file():
        raise ValueError('Refresh requires an existing Ontology snapshot')
    with tempfile.TemporaryDirectory(dir=root.parent) as folder:
        stage=Path(folder)/'next'
        write_vault(graph,stage,language)
        prior=json.loads(index.read_text(encoding='utf-8'))
        after=json.loads((stage/index.name).read_text(encoding='utf-8'))
        for key in set(prior)|set(after):
            if Path(key).name!=key or '/' in key or '\\' in key:
                raise ValueError('Unsafe page name')
            target=root/(key+'.md')
            if target.is_symlink() or (key not in prior and target.exists()):
                raise ValueError('Unmanaged file '+key)
            if key in prior:
                text=target.read_text(encoding='utf-8')
                if sha256(text.encode()).hexdigest()!=prior[key]['file']:
                    raise ValueError('Preserving edited page '+key)
        retired=set(prior)-set(after)
        if retired:
            archive=root/'.retired'/datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
            if archive.parent.is_symlink():
                raise ValueError('Invalid archive path')
            archive.mkdir(parents=True)
            for key in retired:
                (root/(key+'.md')).rename(archive/(key+'.md'))
        for key in after:
            if prior.get(key)!=after[key]:
                (stage/(key+'.md')).replace(root/(key+'.md'))
        (stage/index.name).replace(index)
