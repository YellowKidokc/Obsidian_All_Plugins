"""Offline transport for test_launcher.cjs only."""
import json,sys
from pathlib import Path
sys.path.insert(0,sys.argv[1])
import jobs
cfg=json.load(sys.stdin)
root=Path(cfg.pop('root'))
paper=jobs.manuscript(root/cfg['file'])
assert '<!--ontology:v1 ' not in paper and '%%--- SEMANTIC TAGS' not in paper

def reply(key,model,system,prompt):
    if prompt.startswith('SAPI_08'):
        _,files=jobs.files_for_series(root,root/cfg['file'],cfg)
        return dict(sources=[],report='Matrix',records=[dict(paper_id=p.relative_to(root).as_posix(),essence='Example',strong_tags=[dict(tag='example',weight=1)],descriptors=['example']) for p in files])
    if 'PASS 1 INVENTORY.' in prompt:
        return dict(sources=[],objects=[dict(id='EX',t='Witness',claim='Example',kind='claim',tier=0,order=1,domains=['Reasoning'],part='rule',plain='Example')],occurrences=[])
    if 'PASS 1b MERGE.' in prompt:return dict(sources=[],merge={})
    if 'PASS 2 RELATIONS.' in prompt:return dict(sources=[],edges=[])
    if 'PASS 3 SELF-CHECK.' in prompt:return dict(sources=[],inversion='Example')
    return dict(report='Example',records=[dict(id='example')] if prompt.startswith('API_01') else [],sources=[],
        anti_matches=dict(expected_but_absent=[],unexpected_but_present=[]),sequences=[],cost_split=dict(erasure_cost=None,debt_cost=None))

jobs.run(root,cfg,reply)
