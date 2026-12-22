"""Purely local trace builder and release exporter. No provider transport imports."""
from pathlib import Path
import json
import os
import re
from gate import API, evaluate, revision, PREDICATES, link_flags
from ontology import START, OLD_START, collect, public
from vault import write_vault, refresh_vault
from jobs import sha, safe, load, save, manuscript


def connect(root, folder, receipt, graph):
    paper=receipt['papers'][0]
    body=manuscript(safe(root,paper))
    if sha(json.dumps({paper:body},sort_keys=True))!=receipt['source_hash']:
        raise ValueError('Stale API_15 map for '+paper+'. Re-run this map or archive it.')
    if sha((folder/'graph.json').read_text(encoding='utf8'))!=receipt['result_hash']:
        raise ValueError('Changed API_15 graph: '+paper)
    import tempfile
    from api15_bridge import convert
    with tempfile.TemporaryDirectory() as td:
        staged=Path(td)/'checked'
        summary=convert(folder/'graph.json',staged,receipt['day'],safe(root,paper))
        checked=load(staged/'review.json')
        if summary['held']:
            raise ValueError('Bridge held records for '+paper+': '+str(checked['issues'][:3]))
    data=load(folder/'graph.json')
    occurrences=load(folder/'occurrences.json')
    nodes={}
    for obj in data['nodes']:
        key=obj['id']
        uid='M'+sha(paper+'\n'+key)[:32]
        uses=[dict(role=u.get('role'),quote=u.get('quote')) for u in occurrences if u.get('object_id')==key]
        if not uses or any(not u['quote'] or u['quote'] not in body for u in uses):
            raise ValueError('Missing or unverifiable occurrence: '+key)
        order=obj.get('order')
        if type(order)!=int or not 0<=order<=4:raise ValueError('Unknown order: '+key)
        domains=[s.strip() for s in obj.get('reg','').split(',') if s.strip()]
        occ=dict(run=receipt['run'],source=dict(path=paper,quote=uses[0]['quote']),source_hash=receipt['source_hash'],
                 signature=dict(who=receipt['model'],slot='API_15',original=key),uses=uses,status_date=receipt['day'])
        nodes[key]=dict(id=uid,label=obj['t'],kind=obj['kind'],classes=domains,domains=domains,topics=[],
                        orders=[order],finding='open',plain=obj.get('plain') or '',term='',occurrences=[occ],**API)
    by_id={n['id']:n for n in nodes.values()}
    graph['nodes'].extend(nodes.values())
    for i,row in enumerate(data['edges']):
        a,b=nodes[row['from']],nodes[row['to']]
        quote=row.get('quote')
        if not quote or quote not in body or row['type'] not in PREDICATES:
            raise ValueError('Invalid relationship or exact quote in '+paper)
        eid='R'+sha(json.dumps([a['id'],b['id'],row['type'],quote]))[:32]
        edge={'id':eid,'from':a['id'],'to':b['id'],'predicate':row['type'],'reason':row.get('why'),
              'operation':row.get('operation'),'source':quote,'date':receipt['day'],'run':receipt['run'],
              'slot':'API_15','interpretation':row.get('interpretation'),'independence':row.get('independence_basis'),
              'crossing':row.get('crossing') or None,'crossingReason':row.get('why') if row.get('crossing') else None,**API}
        edge['flags']=link_flags(edge,by_id)
        graph['edges'].append(edge)


def inventory(root):
    notes=[]
    latest={}
    for base,dirs,files in os.walk(root,followlinks=False):
        dirs[:]=[d for d in dirs if not d.startswith('.') and d not in ('Ontology Records','Framework','_SERIES','node_modules')]
        base=Path(base)
        if base.parent.name=='02_API' and base.name.startswith('API_15_CONNECTION_MAP__') and 'receipt.json' in files:
            receipt=load(base/'receipt.json')
            key=receipt['papers'][0]
            if key not in latest or base.stat().st_mtime_ns>latest[key][0].stat().st_mtime_ns:
                latest[key]=(base,receipt)
        if '02_API' in base.parts:continue
        for name in files:
            p=base/name
            if name.endswith('.md') and not p.is_symlink() and (START.encode() in (raw:=p.read_bytes()) or OLD_START.encode() in raw):
                notes.append(p)
    graph=collect(sorted(notes))
    for k in sorted(latest):connect(root,*latest[k],graph)
    ids=[r['id'] for items in graph.values() for r in items]
    if not ids or len(ids)!=len(set(ids)):raise ValueError('No graph or duplicate IDs. Existing trace left alone.')
    return graph


def release(root,graph,ledger):
    cleared=public(graph,ledger)
    if not cleared['nodes']:raise ValueError('No reviewed objects with separate publish_by clearance.')
    destination=safe(root,'Framework')/('Edition-'+revision(cleared)[:20])
    if destination.exists():raise ValueError('Edition already exists. Nothing overwritten.')
    # Use self-contained Markdown. Keep private votes, file paths and raw responses out.
    destination.mkdir(parents=True)
    outgoing={n['id']:{} for n in cleared['nodes']}
    for edge in cleared['edges']:
        outgoing[edge['from']].setdefault(edge['predicate'],[]).append('[[O-'+edge['to']+']]')
    def page(name,properties,body):
        yaml='\n'.join(k+': '+json.dumps(v,ensure_ascii=False) for k,v in properties.items())
        (destination/(name+'.md')).write_text('---\n'+yaml+'\n---\n\n'+body+'\n',encoding='utf8')
    def literal(value):
        return '\n'.join('    '+line for line in str(value).splitlines())
    index=['# Released framework','']
    for node in cleared['nodes']:
        uid=node['id']
        links=['[[L-'+e['id']+']]' for e in cleared['edges'] if uid in (e['from'],e['to'])]
        page('O-'+uid,dict(node,**outgoing[uid]),literal(node['label'])+'\n\n'+literal(node['plain'])+'\n\n'+' · '.join(links))
        index.append('- [[O-'+uid+']]')
    for edge in cleared['edges']:
        page('L-'+edge['id'],edge,'[[O-'+edge['from']+']] → '+edge['predicate']+' → [[O-'+edge['to']+']]\n\n'+literal(edge['reason'])+'\n\n'+literal(edge['source']))
    (destination/'Index.md').write_text('\n'.join(index),encoding='utf8')
    print('Local release: '+str(destination.relative_to(root)))


def rebuild(root,mode):
    graph=inventory(root)
    base=safe(root,'Ontology Records')
    base.mkdir(exist_ok=True)
    decisions=safe(root,'Ontology Records/decisions.json')
    ledger=load(decisions) if decisions.exists() else {}
    if mode=='publish':
        release(root,graph,ledger)
        return
    reviewed=evaluate(graph,ledger)
    target=safe(root,'Ontology Records/Trace')
    if target.exists() and not decisions.exists():
        if any('layer: "framework"' in p.read_text(encoding='utf8') for p in target.glob('O-*.md')):
            raise ValueError('Missing decisions.json. Previous framework left intact.')
    (refresh_vault if target.exists() else write_vault)(reviewed,target,"typed-links-trace")
    draft=evaluate(graph,{})
    review={item['revision']:item for rows in draft.values() for item in rows}
    output=base/('Review-'+revision(review)[:16]+'.json')
    if not output.exists():save(output,review)
    print(f"Offline refresh: {len(graph['nodes'])} objects, {len(graph['edges'])} links. {output.name}")
