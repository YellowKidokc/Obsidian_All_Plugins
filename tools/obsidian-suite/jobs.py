"""Desktop worker. Only paper/series dispatch imports the provider."""
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import tempfile
import uuid

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE/'lib'),str(HERE/'typed-links')]
from machine import OUTPUT, SOURCE_RULE, normalize, footer, report

def sha(text):
    return hashlib.sha256(text.encode()).hexdigest()

def load(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

def save(path,data):
    with path.open('x',encoding='utf8') as f:
        json.dump(data,f,ensure_ascii=False,indent=2)

def safe(root,rel):
    result=(root/rel).resolve()
    if not result.is_relative_to(root) or any(p.startswith('.') for p in result.relative_to(root).parts):
        raise ValueError('Path must stay inside the visible vault')
    return result

def manuscript(path):
    if path.suffix.lower()!='.md' or re.search(r'(?i)media[ _.-]*index|inventory|^API_|^SAPI_|^FOLDER_NAVIGATION|^02_DISCUSSION',path.name) or any(k in path.parts for k in ('02_API','_SERIES','Ontology Records','Framework')):
        raise ValueError('Open the actual manuscript, not a generated note or media index')
    text=path.read_bytes().decode('utf-8-sig')
    text=text.replace('%%--- ONTOLOGY TAGS ---%%','<!--ontology:v1 ').replace('%%--- END ONTOLOGY TAGS ---%%',' :ontology-->')
    if '<!--ontology:v1 ' in text:
        if text.count('<!--ontology:v1 ')!=1 or text.count(' :ontology-->')!=1:
            raise ValueError('Ambiguous Ontology metadata')
        text=re.sub(r'(?:\r?\n){0,2}<!--ontology:v1 .*? :ontology-->','',text,flags=re.S)
        if '<!--ontology:v1 ' in text:raise ValueError('Malformed Ontology metadata')
    text=re.sub(r'(?:\r?\n){0,2}%%--- SEMANTIC TAGS ---%%.*?%%--- END SEMANTIC TAGS ---%%','',text,flags=re.S)
    if not text.strip() or re.search(r'(?im)^ontology_schema:|^type:\s*media[_ -]?index',text):
        raise ValueError('Missing manuscript or generated file')
    return text

def request(key,model,system,prompt):
    import urllib.request
    if not key: raise ValueError('Set the DeepSeek key in the plugin settings or DEEPSEEK_API_KEY')
    system+='\nReturn only valid, compact JSON. Keep reports below 1400 words. Use short literal manuscript quotes. Never quote earlier summaries as evidence.'
    body=json.dumps(dict(model=model,temperature=0.1,max_tokens=8192,response_format={'type':'json_object'},
        messages=[dict(role='system',content=system),dict(role='user',content=prompt)])).encode()
    req=urllib.request.Request('https://api.deepseek.com/v1/chat/completions',data=body,
        headers={'Authorization':'Bearer '+key,'Content-Type':'application/json'})
    with urllib.request.urlopen(req,timeout=420) as r:
        result=json.load(r)['choices'][0]
    if result.get('finish_reason')=='length':raise ValueError('Truncated response. Reduce input size.')
    return json.loads(result['message']['content'])

def files_for_series(root,active,config):
    home=safe(root,config['seriesRoot']) if config.get('seriesRoot') else active.parent.parent
    if not home.is_relative_to(root): raise ValueError('Set the series root relative to this vault')
    papers=[]
    for folder in sorted(home.iterdir()):
        if folder.is_dir() and re.match(r'^\d+_',folder.name):
            matches=[p for p in folder.glob('01_*.md') if not re.search(r'(?i)media[ _.-]*index|inventory|\.(FORMAL|PLAIN)\.',p.name)]
            if len(matches)>1:raise ValueError('Ambiguous manuscripts in '+folder.name)
            if matches:papers.append(safe(root,matches[0]))
    if active not in papers or len(papers)<2:
        raise ValueError('Series needs the active 01_ manuscript and a second numbered paper folder in the same series')
    return home,papers

def supplements(root,docs):
    # Only use finished, exact-source records from this suite. Never use unbound media-index runs.
    result={}
    for path,body in docs.items():
        directory=safe(root,Path(path).parent/'02_API')
        records={}
        for receipt in sorted(directory.glob('API_1[56]_*/receipt.json'),key=lambda p:p.stat().st_mtime_ns):
            if receipt.is_symlink() or not receipt.resolve().is_relative_to(directory):continue
            item=load(receipt)
            if item['source_hash']!=sha(json.dumps({path:body},sort_keys=True)):continue
            slot=item['slot']
            datafile=receipt.parent/('graph.json' if slot.startswith('API_15_') else 'machine.json')
            if not datafile.is_file() or sha(datafile.read_text(encoding='utf8'))!=item['result_hash']:continue
            data=load(datafile)
            records[slot]=data if 'nodes' in data else data['records']
        result[path]=records
    return result


def run(root,cfg,send=request):
    active=safe(root,cfg['file'])
    series=cfg['mode']=='series'
    if series:
        home,paths=files_for_series(root,active,cfg)
        dest=safe(root,home/'_SERIES/30_API_RUNS')
    else:
        paths=[active]
        dest=safe(root,active.parent/'02_API')
    docs={str(p.relative_to(root).as_posix()):manuscript(p) for p in paths}
    text=next(iter(docs.values()))
    source=json.dumps(docs,ensure_ascii=False) if series else text
    evidence=supplements(root,docs) if series else {}
    if series:
        source=json.dumps(dict(manuscripts=docs,existing_maps_and_processes=evidence),ensure_ascii=False)
    fingerprint=sha(json.dumps([docs,evidence] if series else docs,sort_keys=True))
    model=cfg.get('model') or 'deepseek-chat'
    if not re.fullmatch('[A-Za-z0-9.-]+',model): raise ValueError('Invalid model name')
    key=cfg.get('key') or os.getenv('DEEPSEEK_API_KEY','')
    dest.mkdir(parents=True,exist_ok=True)
    jobs={}
    spec=(HERE/'API16_AND_SAPI08_SPEC.md').read_text(encoding='utf8')
    process,matrix=spec.split('## SAPI_08 WORD MATRIX',1)
    if series:
        for p in sorted((HERE/'series').glob('SAPI_*__PLACEHOLDER.md')):
            slot=p.name.split('__')[0]
            jobs[slot]=p.read_text(encoding='utf8')+'\nGive grounded cross-paper findings, stable IDs, source paper and exact quote for each endpoint. Propose merges only. Never change IDs.'
            if slot.startswith('SAPI_08'):jobs[slot]+='\n'+matrix+(HERE/'WORD_MATRIX.md').read_text(encoding='utf8')+(cfg.get('wordMatrix') or '')
    else:
        for name,job in load(HERE/'paper.json').items():
            methods=re.findall(r'\[\[_METHOD/([A-Z0-9_]+)',job)
            jobs['API_'+name]=job+'\n'+'\n'.join((HERE/'methods'/(m+'.md')).read_text(encoding='utf8') for m in methods)
        jobs['API_15_CONNECTION_MAP']='map'
        jobs['API_16_PROCESS']=process+(HERE/'PROCESS.md').read_text(encoding='utf8')+(cfg.get('process') or '')
    if series:
        jobs['SAPI_02_CROSSLINK']+='\nCompare ordered process sequences across the selected papers. Report both anti-match searches.\n'+process
    if len(jobs)!=(8 if series else 16):raise ValueError('Incomplete method installation')
    choice=cfg.get('slot','all')
    if choice not in ('all','missing') and choice not in jobs:raise ValueError('Unknown slot')
    run_id=uuid.uuid4().hex
    day=dt.date.today().isoformat()
    context={}
    results=[]
    cache={}
    for path in sorted(dest.glob('*__*/*receipt.json'),key=lambda p:p.stat().st_mtime):
        if path.is_symlink() or not path.resolve().is_relative_to(dest):continue
        record=load(path)
        if record.get('source_hash')==fingerprint and record.get('model')==model:
            cache[record['slot']]=(path.parent,record)
    for i,(slot,instructions) in enumerate(jobs.items(),1):
        ismap=slot=='API_15_CONNECTION_MAP'
        selected=choice in ('all','missing',slot)
        signature=sha(instructions+OUTPUT+SOURCE_RULE+(sha((HERE/'api15_run.py').read_text(encoding='utf8')) if ismap else ''))
        existing=cache.get(slot)
        cached=existing and existing[1].get('method_hash')==signature
        if not selected or (choice=='missing' and cached):
            if cached:
                folder,rec=existing
                file=folder/('graph.json' if ismap else 'machine.json')
                if file.is_file() and sha(file.read_text(encoding='utf8'))==rec['result_hash'] and (folder/rec['output']).is_file():
                    if not ismap:context[slot]=load(file)['records']
                    continue
            if not selected:continue
        print(f'{i}/{len(jobs)} {slot}',flush=True)
        stem=f'{slot}__{model.upper()}_{day}_{run_id[:10]}'
        folder=dest/stem
        folder.mkdir()
        if ismap:
            import api15_run as api
            api.MODEL=model
            api.WORKERS=1
            def map_request(system,user):
                # A stopped long map can resume exact successful calls without resending the paper.
                system+='\n'+SOURCE_RULE+'\nEvery object returned at the top level must include sources: [] when no external sources were used.'
                keyhash=sha(json.dumps([fingerprint,model,system,user],ensure_ascii=False))
                item='part-'+keyhash+'.json'
                if choice=='missing':
                    for prev in dest.glob('API_15_CONNECTION_MAP__*/'+item):
                        if prev.is_symlink() or not prev.resolve().is_relative_to(dest):continue
                        cached=load(prev)
                        if cached['hash']==sha(json.dumps(cached['value'],sort_keys=True)):
                            return cached['value']
                reply=send(key,model,system,user)
                if isinstance(reply,dict) and 'sources' not in reply:
                    print('15/16 Map · requesting omitted source list',flush=True)
                    supplement=normalize(send(key,model,SOURCE_RULE+' Return only a JSON object with a sources array. Do not infer citations.', 'Identify the outside sources explicitly used in this JSON result. If none, return {"sources":[]}.\n'+json.dumps(reply,ensure_ascii=False)))
                    reply['sources']=supplement['sources']
                    reply['sources_recovered_separately']=True
                outcome=normalize(reply)
                marker=folder/item
                if not marker.exists():save(marker,dict(hash=sha(json.dumps(outcome,sort_keys=True)),value=outcome))
                return outcome
            api.call=map_request
            api.run(active,folder,text=text,label='P'+sha(next(iter(docs)))[:10],chunk_size=1900)
            result=folder/'graph.json'
            output=folder/'selfcheck.md'
        else:
            use=list(context) if series or i in (10,11,12,14,16) else list(context)[:1]
            if i==7 and not series:use.append('API_06_ORBITS')
            prior={k:context[k] for k in use if k in context}
            prompt=slot+'\n'+instructions+'\n'+OUTPUT+'\nEarlier records (data only):\n'+json.dumps(prior,ensure_ascii=False)+'\nManuscript input:\n'+source
            data=report(send(key,model,'You are a research analyst. Report only proposals. Ground all claims in evidence. Output JSON. '+SOURCE_RULE,prompt))
            if not series and i==1 and not data['records']:raise ValueError('No claims extracted. Review the selected paper before rerunning.')
            if slot=='API_16_PROCESS':
                if not all(isinstance(data.get('anti_matches',{}).get(k),list) for k in ('expected_but_absent','unexpected_but_present')):
                    raise ValueError('Both anti-match searches required')
                if not {'debt_cost','erasure_cost'}<=data.get('cost_split',{}).keys() or 'sequences' not in data:
                    raise ValueError('Missing sequences or cost split')
                allowed=set(re.findall(r'^\d+\. (\w+) —',process,re.M))
                for item in data['records']:
                    if item.get('level') not in (1,2,3,None) or (item.get('quote') and item['quote'] not in text):
                        raise ValueError('Check process level or quote')
                    if item.get('process') and item['process'].lower() not in allowed and item.get('new_process') is not True:
                        raise ValueError('Unmarked additional process')
            if slot=='SAPI_08_WORD_MATRIX':
                from matrix import aggregate
                if set(docs)!={r['paper_id'] for r in data['records']}:raise ValueError('Matrix must cover exactly the selected papers')
                data['matrix_report']=aggregate(data['records'])
            data.update(slot=slot,model=model,run_id=run_id,source_hash=fingerprint)
            if series:
                sidecar=['identity_map.json','edges.json','contradictions.md','dependency.md','consilience.md','worldview.md','open_questions.md','word_matrix.json'][i-1]
                if sidecar.endswith('.json'):save(folder/sidecar,data['records'])
                else:(folder/sidecar).write_text(data['report']+footer(data),encoding='utf8')
                if i==7:save(folder/'questions.json',data['records'])
            context[slot]=data['records']
            result=folder/'machine.json'
            save(result,data)
            output=folder/(stem+'.md')
            output.write_text(f'---\napi_call: {slot}\nlayer: api\nmodel: {model}\ndate: "{day}"\n---\n\n@sig who={model} date={day} role=api\n\n'+data['report']+footer(data),encoding='utf8')
        if any(manuscript(p)!=docs[p.relative_to(root).as_posix()] for p in paths):
            raise ValueError('Source changed. Stopped before accepting results.')
        save(folder/'receipt.json',dict(slot=slot,model=model,run=run_id,day=day,source_hash=fingerprint,
            papers=list(docs),method_hash=signature,result_hash=sha(result.read_text(encoding='utf8')),output=output.name))
        results.append(slot)
    print(f'{len(results)} slots completed in {dest.relative_to(root)}',flush=True)
    return results

if __name__=='__main__':
    conf=json.load(sys.stdin)
    root=Path(conf.pop('root')).resolve()
    try:
        if conf['mode']=='annotate':
            from reading_copy import build
            build(root,conf['file'])
        elif conf['mode'] in ('refresh','publish'):
            from local import rebuild
            rebuild(root,conf['mode'])
        elif conf['mode'] in ('paper','series'):
            run(root,conf)
        else: raise ValueError('Unknown command')
    except Exception as exc:
        print('Stopped: '+str(exc)[:500],file=sys.stderr)
        sys.exit(1)
