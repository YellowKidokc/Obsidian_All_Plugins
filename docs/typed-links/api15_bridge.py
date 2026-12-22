# @sig who=gpt-61 date=2026-12-20 role=author
"""Local conversion. No API access. No framework writes."""
from pathlib import Path
from datetime import date
import argparse, hashlib, json, re
import yaml
from check import graph, schema, validate, ValidationError

def load(p):
    return json.loads(p.read_text(encoding="utf-8-sig"))

def convert(path, out, stamp, paper=None):
    date.fromisoformat(stamp)
    data=load(path)
    meta=data.get("meta",{})
    source=meta.get("paper") or path.name
    text=paper.read_text(encoding="utf-8-sig") if paper else None
    extra={}
    if path.name=="graph.json":
        for item in ["objects","occurrences","proposed_by_model","selfcheck","edges"]:
            f=path.with_name(item+".json")
            if f.exists(): extra[item]=load(f)
    if "edges" in extra and data["edges"]!=extra["edges"]:
        raise ValueError("graph and edges disagree")
    objects={r["id"]:r for r in extra.get("objects",[])}
    domainset=schema["oneOf"][0]["properties"]["class"]["enum"]
    fallback={"formal":"Reasoning","spiritual":"Foundational","embodied":"Personal",
              "embodied (historical)":"Historical"}
    defaults=dict(author="gpt-61",date=stamp,review_status="pending",layer="api",
                  visibility="research",status="open",source=source)
    records={};issues=[];seen=set();held=[];links=set()
    def flag(key,why): issues.append(dict(id=key,issue=why))
    def accept(r):
        key=r["id"]
        if not isinstance(key,str) or key.casefold() in seen:raise ValueError("ambiguous ID "+str(key))
        seen.add(key.casefold())
        if key.split('.')[0].upper() in {'CON','NUL','AUX','PRN'} or re.fullmatch(r'(COM|LPT)[0-9]',key.split('.')[0],re.I):
            raise ValueError("reserved filename")
        try:validate(r)
        except ValidationError as e:
            flag(key,'schema: '+str(e.validator));held.append(key);return
        records[key]=r
    for n in data['nodes']:
        k=n['id'];o=objects.get(k,{})
        domains=o.get("domains") or n.get("domains") or str(n.get("reg","")).split(", ")
        primary=next((x for x in domains if x in domainset),None)
        if not primary and n.get('reg') in fallback:
            primary=fallback[n['reg']];flag(k,"provisional domain from register")
        title=n.get('t') or n.get('title')
        plain=n.get('plain') or n.get('claim')
        if not n.get('plain'):flag(k,'plain uses claim text, readability unreviewed')
        if type(n.get('order'))!=int or n['order'] not in range(5):flag(k,'truth order unresolved')
        rec=dict(defaults,record='object',id=k,title=title,plain=plain,order=n.get('order'))
        rec['class']=primary
        if n.get('kind'):rec['kind']=n['kind']
        accept(rec)
    for index,e in enumerate(data['edges']):
        a,b,t=e['from'],e['to'],e['type']
        why=e.get('justification') or e.get('why') or ''
        key=e.get('id') or 'REL.'+hashlib.sha256(json.dumps([source,a,t,b,e.get('quote')],ensure_ascii=False).encode()).hexdigest()[:20]
        bad=[]
        if not why.strip():bad.append('no reason')
        if not e.get('operation'):bad.append('no operation')
        if not str(e.get('quote') or '').strip():bad.append('no quote')
        elif text is not None and e['quote'] not in text:bad.append('quote absent from paper')
        elif text is None:flag(key,'quote not checked against paper')
        if t=='independently_confirms' and not str(e.get('independence_basis') or '').strip():
            bad.append('needs separate independence rationale')
        if t=='supports' and records.get(a,{}).get('kind')=='source' and not str(e.get('interpretation') or '').strip():
            bad.append('source interpretation missing')
        if a==b or a not in records or b not in records:bad.append('endpoint unresolved')
        else:
            x,y=records[a]['order'],records[b]['order']
            expected=f'{x} -> {y}' if x!=y else ''
            if (e.get('crossing') or '')!=expected:bad.append('crossing mismatch, expected '+(expected or 'none'))
        triplet=(a,t,b)
        if triplet in links:bad.append('duplicate relationship')
        if bad:
            for why_bad in bad:flag(key,why_bad)
            held.append(key);continue
        rec=dict(defaults,record='edge',id=key,type=t,justification=why,operation=e['operation'],
                 reviewer=None,to='[['+b+']]',source=e.get('source') or source)
        rec['from']='[['+a+']]'
        if expected:rec['crossing']=expected
        accept(rec)
        if key in records:links.add(triplet)
    if not records:raise ValueError('no valid records')
    out.mkdir(parents=True,exist_ok=False)
    notes=out/'notes';notes.mkdir()
    for k,r in records.items():
        body='---\n'+yaml.safe_dump(r,allow_unicode=True,sort_keys=False)+'---\n@sig who=gpt-61 date='+stamp+' role=edit\n'
        (notes/(k+'.md')).write_text(body,encoding='utf8')
    checked=graph(notes,{})
    assert checked==records
    # Preserve input and all fields separately. The array index is the original occurrence.
    summary=dict(objects=len(data['nodes']),edges=len(data['edges']),
        objects_staged=sum(r['record']=='object' for r in records.values()),
        edges_staged=len(links),held=len(held),promoted=0)
    assert len(records)+len(held)==summary['objects']+summary['edges']
    edge_ids=[e.get("id") or "REL."+hashlib.sha256(json.dumps([source,e["from"],e["type"],e["to"],e.get("quote")],ensure_ascii=False).encode()).hexdigest()[:20] for e in data['edges']]
    for filename,doc in [('input',data),('companions',extra),('review',dict(summary=summary,
            sha256=hashlib.sha256(path.read_bytes()).hexdigest(),edge_ids_in_source_order=edge_ids,
            held=held,issues=issues))]:
        (out/(filename+'.json')).write_text(json.dumps(doc,indent=2,ensure_ascii=False),encoding='utf8')
    return summary

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('graph',type=Path)
    parser.add_argument('output',type=Path)
    parser.add_argument('--date',default=date.today().isoformat())
    parser.add_argument('--paper',type=Path)
    a=parser.parse_args()
    print(convert(a.graph,a.output,a.date,a.paper))

