import json
import subprocess
import sys
import tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'reader'))
import ontology as o

edition=dict(series='God IS   /   A worked example', palette='brown', kicker='01   •   Story and responsibility',
             title='A cry in the night', story='“I heard my child cry and knew I needed to go to him.”\n\nWhat did the parent hear? How did they know whose voice it was? And did they go? Each question asks for a different kind of evidence.',
             paperTitle='What follows from a cry?',
             paper='Illustrative analysis based on David Lowe’s “Why we ask in this order.”\n\nLet F denote fear and C a cry. Even if F implies C, observing C does not establish F. Hunger is a competing explanation. A recording could establish that there was a sound while leaving its cause unresolved.\n\nThe practical inference needs a further premise. Suppose the child may be in danger, the listener is responsible for the child, and checking is safe. If a caregiver ought to check a credible danger under these conditions, a reason to check follows. The story alone does not establish all those conditions.\n\nA report of what the speaker believed they ought to do leaves their actual conduct open. The example supplies no independent witness to that conduct.')
with tempfile.TemporaryDirectory() as td:
    d=Path(td)
    subprocess.run(['node','tests/smoke.cjs',td],check=True,cwd=root)
    note=d/'Note.md'
    data=o.read(note)
    assert o.read(next(d.glob('*.html')))==data
    rendered=d/'research.html'
    rendered.write_text(o.research(note))
    assert o.read(rendered)==data
    graph=o.collect([note,rendered])
    assert len(graph['nodes'])==5 and len(graph['edges'])==4
    assert not o.public(graph,{})['nodes']
    from vault import write_vault
    from gate import evaluate, decision
    import yaml
    drafts=evaluate(graph,{})
    assert all(r["layer"]=="api" and r["promoted_by"] is None for group in drafts.values() for r in group)
    a=dict(reviewer="Demo A",independent=True,review="Illustrative review A",vote="accept")
    b=dict(reviewer="Demo B",independent=True,review="Illustrative review B",vote="accept")
    accepted=dict(votes=[a,b],promoted_by="Demo crew",promoted_date="2026-12-20",publish_by="Demo only")
    split=dict(accepted,votes=[a,dict(b,vote="reject")])
    sample=drafts['nodes'][0]
    for bad in ['single name',dict(accepted,votes=[a,a]),dict(accepted,votes=[a]),split,
                dict(split,ruling=dict(by="Demo A",decision="accept",reason="Test")),
                dict(accepted,votes=[a,dict(b,independent=False)]),dict(accepted,promoted_date=None)]:
        assert decision(sample,bad) is None
    assert decision(sample,dict(split,ruling=dict(by="David",decision="accept",reason="Synthetic test"))) is not None
    approvals={i["revision"]:accepted for group in drafts.values() for i in group}
    assert not o.public(graph,{k:"Review only" for k in approvals})['nodes']
    assert not o.public(graph,{k:dict(accepted,publish_by=None) for k in approvals})['nodes']
    partial=dict(approvals)
    del partial[drafts['edges'][0]['revision']]
    assert len(o.public(graph,partial)['edges'])==3
    vault=d/'Projection'
    write_vault(evaluate(graph,partial),vault)
    def fm(path): return yaml.safe_load(path.read_text().split('---\n')[1])
    pages=[fm(p) for p in vault.glob('*.md')]
    import jsonschema
    schema=json.loads((root/'reader/ontology.schema.json').read_text())
    check=jsonschema.Draft202012Validator(schema)
    for page in pages: check.validate(page)
    assert len(pages)==14
    assert {p['role'] for p in pages if p['record']=='occurrence'}=={'premise','conclusion'}
    from gate import link_flags
    independent=dict(graph['edges'][0],predicate='independently_confirms',independence=None)
    assert 'missing_independence' in link_flags(independent,{r['id']:r for r in graph['nodes']})
    assert any(r.get('api_challenges') for r in pages)
    assert any(len(r.get('depends_on',[]))==1 for r in pages)
    assert not any(r.get('challenges') for r in pages)
    subprocess.run(['node','tests/trace.cjs',str(vault)],check=True,cwd=root)
    from vault import refresh_vault
    refresh_vault(evaluate(graph,approvals),vault)
    assert any(fm(p).get('challenges') for p in vault.glob('O-*.md'))
    page=vault/'Health.md'
    page.write_text(page.read_text()+'Handwritten note')
    try:refresh_vault(drafts,vault)
    except ValueError:pass
    else:raise AssertionError('Manual edit overwritten')
    assert page.read_text().endswith('Handwritten note')
    if len(sys.argv)>2:
        write_vault(drafts,Path(sys.argv[2]))
    print('Passed review gate, split ruling, YAML projection and independent release checks.')
    public=o.public(graph,approvals)
    assert len(public['edges'])==4
    demo=d/'demo.html'
    html=o.render(public,edition)
    assert 'PRIVATE' not in html and 'Note.md' not in html
    demo.write_text(html)
    graph['nodes'][0]['label']='Edited'
    assert len(o.public(graph,approvals)['edges'])==3
    note.write_text('Edited '+note.read_text())
    try: o.read(note)
    except ValueError: pass
    else: raise AssertionError('stale note')
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
        page=browser.new_page()
        errors=[]
        page.on('pageerror',lambda error:errors.append(error))
        page.set_default_timeout(3000)
        page.route('https://example.test/**',lambda route:route.fulfill(body=html,content_type='text/html'))
        page.goto('https://example.test/')
        page.locator('.primary').click()
        assert page.locator('#panel select option').count()==23
        page.locator('.link').first.click()
        page.select_option('#panel select',label='Show me how you got here')
        assert page.locator('.link').count()==2
        page.locator('.link').first.click()
        page.select_option('#panel select',label='What if this fails?')
        assert page.locator('.link').count()==1
        page.reload()
        page.reload()
        assert 'I heard a cry' in page.locator('#focus').inner_text()
        page.set_viewport_size({'width':375,'height':790})
        assert page.evaluate('document.body.scrollWidth<=innerWidth')
        assert not errors,errors
        browser.close()
    if len(sys.argv)>1:Path(sys.argv[1]).write_text(html)
    print('Passed Markdown, private HTML, approvals, stale data, reader navigation and mobile checks.')
