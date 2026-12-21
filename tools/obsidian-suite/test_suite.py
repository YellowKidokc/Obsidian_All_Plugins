"""End-to-end simulation. Run on packaged directory with no live vault or network."""
import json,subprocess,tempfile,sys,os,shutil
from pathlib import Path
dist=Path(sys.argv[1]).resolve()
sys.path[:0]=[str(dist),str(dist/'desktop')]
import install
def enter(pid):
    path=dist/'plugins'/pid/'engine'
    sys.path.insert(0,str(path))
    return path

with tempfile.TemporaryDirectory() as td:
    d=Path(td)
    os.environ['LOCALAPPDATA']=str(d/'Local')
    os.environ['APPDATA']=str(d/'Roaming')
    src=d/'Fixture'
    (src/'.obsidian').mkdir(parents=True)
    for name in ('app','workspace','core-plugins','community-plugins'):
        (src/'.obsidian'/(name+'.json')).write_text('[]' if 'plugins' in name else '{}')
    names=['01_FIRST/01_GI.01.FIRST.md','02_SECOND/01_GI.02.SECOND.md']
    quote='A premise supports a conclusion.'
    for n in names:
        (src/n).parent.mkdir()
        (src/n).write_text('# '+n+'\n\n'+quote)
    root=d/'Copies'/'Test vault'
    shutil.copytree(src,root)
    install.install(root)
    keyfile=root/'.obsidian/plugins/ontology/data.json'
    keyfile.write_text('{"existing":true}')
    install.install(root)
    assert len(list((root/'.obsidian/plugins').glob('*/manifest.json')))==13 and 'existing' in keyfile.read_text()
    import common,doctor,vault_map as vm,quantum_gui
    common.APP.mkdir(parents=True)
    config=common.APP/'obsidian.json'
    config.write_text(json.dumps({'vaults':{'test':{'path':str(root)}}}))
    vm.closed=lambda:None
    doctor.closed=lambda:None
    doctor.running=lambda:{}
    doctor.approve=lambda text:True
    def blocked():raise ValueError('Busy')
    vm.closed=blocked
    try:vm.change(root,'dot',lambda t:True)
    except ValueError:pass
    else:raise AssertionError('open vault')
    vm.closed=lambda:None
    assert not vm.change(root,'dot',lambda t:False)
    rec=vm.change(root,'dot',lambda t:True)
    assert not root.exists()
    vm.change(Path(rec['dst']),'dot',lambda t:True,rec)
    assert root.exists()
    rec=vm.change(root,'list',lambda t:True)
    assert not common.read(config)['vaults']
    vm.change(root,'list',lambda t:True,rec)
    assert common.read(config)['vaults']
    snap=vm.snapshot([root.parent])
    assert str(root) in snap
    rows=doctor.diagnose(root,nas=root.parent)
    assert len(rows)==18 and doctor.write_report(root,rows).exists()
    doctor.fix(root,2);doctor.fix(root,3)
    lib=quantum_gui.Library(d/'state')
    v=lib.add_vault(root.name,root)
    pid=lib.register(v,names[0]);lib.show_here(pid,v,'02_SECOND')
    assert len(lib.snapshot()['papers'])==len(lib.snapshot()['locations'])==1
    print('PASS installation, settings, open-vault guard, undo, list, map, 18 checks, recovery and Quantum')
    enter('paper-api')
    import jobs
    calls=[]
    def fake(key,model,system,prompt):
        calls.append(prompt[:25])
        result={'sources':[dict(who='Synthetic',work='Example',year=2000,url_or_doi=None,used_for='test')]}
        if 'PASS 1 INVENTORY.' in prompt:
            result.update(objects=[dict(id=i,t=i,claim=quote,kind='claim',tier=0,order=j,domains=['Reasoning'],part='rule',plain='Example') for j,i in enumerate(['A','B'])],
                            occurrences=[dict(object_id=i,quote=quote,paragraph_id='P002',role='premise') for i in ['A','B']])
        elif 'PASS 1b MERGE.' in prompt:result.update(merge={})
        elif 'PASS 2 RELATIONS.' in prompt:
            result.update(edges=[{'from':'B','to':'A','type':'depends_on','why':'Requires a premise','quote':quote,'operation':'derivation','crossing':'1 -> 0'}])
        elif 'PASS 3 SELF-CHECK.' in prompt:result.update(inversion='Example')
        else:
            result.update(report='Example',records=[dict(id='Example')] if prompt.startswith('API_01') else [])
            if prompt.startswith('SAPI_01'):assert 'API_15_CONNECTION_MAP' in prompt and 'existing_maps_and_processes' in prompt
            if prompt.startswith('API_16'):
                assert 'generation —' in prompt
                result.update(anti_matches=dict(expected_but_absent=[],unexpected_but_present=[]),sequences=[],cost_split=dict(erasure_cost=None,debt_cost=None))
            if prompt.startswith('SAPI_08'):
                result['records']=[dict(paper_id=p,essence='Same',strong_tags=[dict(tag='premise',weight=1)],descriptors=['test']) for p in names]
        return result
    cfg=dict(file=names[1],mode='paper',slot='all')
    assert len(jobs.run(root,cfg,fake))==16 and len(calls)==19
    assert not (root/'01_FIRST/02_API').exists()
    cfg['slot']='missing'
    assert not jobs.run(root,cfg,fake) and len(calls)==19
    jobs.HERE=enter('series-api')
    cfg.update(mode='series',slot='all')
    assert len(jobs.run(root,cfg,fake))==8 and len(calls)==27
    from matrix import score
    assert score([dict(strong_tags=[dict(tag='premise',weight=.5)],featured=True)],'premise')[0]['score']==100
    print('PASS all 16+8 slots, missing-only cache, matrix and exact manuscript')
    engine=enter('typed-links')
    from reading_copy import build
    original=root/names[1]
    annotated=original.read_text()+'\n\n%%--- SEMANTIC TAGS ---%%\n%%tag::Idea::abc::"A premise"::null%%\n%%tag::Question::def::"Where is the evidence?"::abc::@Review%%\n%%--- END SEMANTIC TAGS ---%%'
    old=original.read_bytes()
    original.write_text(annotated)
    copy=build(root,names[1])
    assert '16 paper reports' in copy.read_text() and '1 direct matches' in copy.read_text()
    assert original.read_text()==annotated and build(root,names[1])==copy
    copy.write_text('My edits')
    assert build(root,names[1])!=copy and copy.read_text()=='My edits'
    original.write_bytes(old)
    print('PASS annotated copy, report receipts, footnotes and edit protection')
    def local(mode,ok=True):
        p=subprocess.run([sys.executable,'-I','-S','-B',str(engine/'jobs.py')],text=True,capture_output=True,input=json.dumps(dict(mode=mode,root=str(root))))
        assert (p.returncode==0)==ok,(p.stdout,p.stderr)
    local('refresh');local('refresh');local('publish',False)
    base=root/'Ontology Records'
    rev=common.read(next(base.glob('Review-*.json')))
    assert len(rev)==3
    approve={'votes':[dict(reviewer=n,independent=True,vote='accept',review='synthetic') for n in ('Reviewer 1','Reviewer 2')],
        'promoted_by':'test','promoted_date':'2026-12-20','publish_by':'test'}
    (base/'decisions.json').write_text(json.dumps({key:approve for key in rev}))
    local('refresh');local('publish')
    assert len(list((root/'Framework').rglob('*.md')))==4
    assert not list((root/'Framework').rglob('*.json'))
    assert (root/names[1]).read_bytes()==(src/names[1]).read_bytes()
    local('publish',False)
    print('PASS bridge, manifest refresh, denial, publication, source integrity and duplicate release guard')
