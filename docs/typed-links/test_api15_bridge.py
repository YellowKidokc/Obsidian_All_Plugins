# @sig who=gpt-61 date=2026-12-20 role=author
import json, unittest, tempfile
from pathlib import Path
from api15_bridge import convert
from check import graph,trace

class Bridge(unittest.TestCase):
    def test_transfer(self):
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp)
            a=dict(id='A',kind='claim',order=1,t='Arithmetic',plain='Two tens make twenty.',reg='Mathematics, Reasoning')
            b=dict(id='B',kind='source',order=3,t='Log',plain='Two payments of ten.',reg='Historical')
            e={'from':'B','to':'A','type':'illustrates','operation':'investigation',
               'why':'An instance of the sum.','crossing':'3 -> 1','quote':'Two payments of ten.'}
            f=d/'graph.json';paper=d/'paper.md';paper.write_text(e['quote'])
            extra=[dict(object_id='B',paragraph_id='P1',quote=e['quote'],role='illustration')]
            (d/'occurrences.json').write_text(json.dumps(extra))
            (d/'proposed_by_model.json').write_text(json.dumps([dict(e,type='supports')]))
            for n,updates in enumerate([{},dict(crossing='1 -> 3'),dict(type='independently_confirms'),
                                      dict(type='supports'),dict(quote='missing'),dict(why='')]):
                data=dict(meta={'paper':'demo'},nodes=[a,b],edges=[dict(e,**updates)])
                f.write_text(json.dumps(data))
                out=d/str(n)
                report=convert(f,out,'2026-12-20',paper)
                self.assertEqual(report['edges_staged'],int(n==0))
                self.assertEqual(json.loads((out/'input.json').read_text()),data)
                self.assertEqual(json.loads((out/'companions.json').read_text())['occurrences'],extra)
                r=graph(out/'notes',{})
                self.assertRaises(ValueError,trace,r,'A','public')
                if n==0:self.assertEqual(trace(r,'A','research')['incoming'][0][1],'illustrates')

