# @sig who=gpt-61 date=2026-12-20 role=author
"""Run python -B grace_pilot.py. Synthetic research notes live only in a temp folder."""
from pathlib import Path
from tempfile import TemporaryDirectory
import yaml
from check import graph

chapter = 'AX_GI_14_FL_01_GRACE_AS_EXTERNAL_REPAIR.md, opening'
brief = 'BRIEF_15_Error_Correction_and_External_Reference.md, external reference'
tangent = '14T-GRACE_FIVE_FORCED_PROPERTIES.md, claim-support sentence'
pilot = 'GPT-61 reconstruction for review, 2026-12-20'
rows = {}
def obj(key, group, kind, order, sentence, source=pilot):
    rows[key]=dict(id=key, record='object', order=order, kind=kind, title=sentence,
                   plain=sentence, source=source, **{'class':group})

def edge(key, a, rel, b, reason, source=pilot, op='investigation'):
    r=dict(id=key,record='edge',type=rel,operation=op,justification=reason,
           source=source,reviewer=None,**{'from':'[['+a+']]','to':'[['+b+']]'})
    x,y=rows[a]['order'],rows[b]['order']
    if x!=y:r['crossing']=f'{x} -> {y}'
    rows[key]=r

obj('Q','Reasoning','question',4,'Can I restore what I no longer have?')
obj('D','Language','definition',1,'Outside means beyond the resources available to the damaged part.')
obj('P','Mathematics','claim',1,'Two distinct originals leave exactly the same surviving record.')
obj('C','Reasoning','claim',1,'The record alone cannot guarantee recovery of the original.')
obj('B','Reasoning','claim',0,'Human moral repair requires something no unaided person retains.',chapter)
obj('G','Reasoning','claim',0,'Grace requires an external source.',tangent)
obj('H','Reasoning','claim',4,'Receiving grace need not mean earning it.',chapter)
obj('S','Academic','source',1,'A research brief about recovering damaged information.',brief)
obj('O','Apologetics','objection',1,'An intact backup inside the larger system could restore the damaged part.')
obj('U','Reasoning','question',4,'What rules out an intact human capacity for repair?')
obj('T','Architecture','domain',0,'Theology')
obj('I','Architecture','domain',1,'Information theory')
edge('L01','G','belongs_to','T','Grace is being discussed as a Christian teaching.')
edge('L02','G','belongs_to','I','The proposed comparison uses an information model. This is a topic link only.')
edge('L03','D','defines','G','Specifies the proposed sense of external, without identifying the source.')
edge('L04','G','corresponds_to','Q','Candidate answer to the personal question.')
edge('L05','C','derived_from','P','A decoder given identical input cannot always return different correct originals.',pilot,'derivation')
edge('L06','G','depends_on','C','This particular argument uses an information limit as a model for moral loss.',pilot,'derivation')
edge('L07','G','depends_on','B','A further premise about persons is required even if the model holds.',pilot,'derivation')
edge('L08','H','depends_on','G','This proposed route treats grace as received. External origin alone does not entail that it is free.',pilot,'derivation')
edge('L09','S','supports','C','The brief motivates the limited recovery example. Its broader claims are not assumed.',brief)
edge('L10','O','challenges','B','The larger system might still hold what one damaged part lost.',pilot,'inversion')
edge('L11','U','challenges','B','An unresolved question about what resources remain in the person.')
edge('L12','U','corresponds_to','G','The answer affects whether the proposed application works.')

def write(folder, records):
    for key,r in records.items():
        d=dict(r,layer='api',status='open',review_status='pending',date='2026-12-20',author='gpt-61')
        (folder/(key+'.md')).write_text('---\n'+yaml.safe_dump(d,sort_keys=False)+
            '---\n@sig who=gpt-61 date=2026-12-20 role=author\n',encoding='utf8')

def views(data,removed=()):
    objects={k:r for k,r in data.items() if r['record']=='object'}
    edges=[(r['from'][2:-2],r['type'],r['to'][2:-2]) for r in data.values() if r['record']=='edge']
    # One candidate argument per conclusion here. A missing premise invalidates this route only.
    required=[(a,b) for a,t,b in edges if t in ('depends_on','derived_from')]
    affected=set(removed)
    while True:
        nxt=affected|{a for a,b in required if b in affected}
        if nxt==affected:break
        affected=nxt
    alive=[e for e in edges if not {e[0],e[2]}.intersection(removed)]
    return dict(argument=alive,dependency=sorted(affected-set(removed)),
        contradiction=[e for e in alive if e[1]=='contradicts'],
        questions=sorted(k for k,r in objects.items() if r['kind']=='question' and k not in removed and r['status']=='open'))

def test():
    with TemporaryDirectory() as tmp:
        path=Path(tmp)
        write(path,rows)
        d=graph(path,{})
        normal=views(d)
        assert len(normal['argument'])==12 and normal['questions']==['Q','U']
        assert not normal['contradiction']
        assert views(d,['P'])['dependency']==['C','G','H']
        assert views(d,['B'])['dependency']==['G','H']
        assert views(d,['S'])['dependency']==[]
        assert views(d,['O'])['dependency']==[]
        assert views(d)==normal
        # A positive control, not a contradiction attributed to the source papers.
        obj('X','Reasoning','claim',1,'The record alone always guarantees recovery.')
        edge('L13','X','contradicts','C','Synthetic opposite under the identical recovery conditions.')
        write(path,{'X':rows.pop('X'),'L13':rows.pop('L13')})
        assert views(graph(path,{}))['contradiction']==[('X','contradicts','C')]
        # Deliberate negative control: does v1 catch a baseless independence label?
        weak=dict(rows['L09'],type='independently_confirms',justification='Same brief, repeated.')
        write(path,{'L09':weak})
        graph(path,{})
        print('Known gap reproduced: v1 accepts an unsupported independence label.')
        print('PASS: 12 objects, 12 links, four views, removal/restoration and explicit conflict control.')

if __name__=='__main__':test()
