# @sig who=gpt-61 date=2026-12-20 role=author
import unittest,tempfile,shutil
from pathlib import Path
from check import graph,read,trace,HERE

class Gate(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder=Path(tmp.name)/'notes'
        shutil.copytree(HERE/'example',self.folder)
        self.votes={}

    def runcheck(self):
        return graph(self.folder,self.votes)

    def edit(self,key,*changes):
        f=self.folder/(key+'.md')
        s=f.read_text(encoding='utf8')
        for a,b in changes:
            self.assertIn(a,s)
            s=s.replace(a,b)
        f.write_text(s,encoding='utf8')
        return f

    def promote(self,key,visibility='public'):
        f=self.edit(key,('reviewer: null','') if key=='R01' else ('id:', 'id:'),
          ('layer: api',f'layer: framework\nvisibility: {visibility}\nreviewer: demo1\npromoted_by: demo2\npromoted_date: 2026-12-20'),
          ('pending','approved'))
        self.votes[key]=dict(sha256=read(f)[1],votes={'demo1':'yes','demo2':'yes'},
          independent_review=True,promoted_by='demo2',promoted_date='2026-12-20')

    def test_proposals(self):
        r=self.runcheck()
        self.assertRaises(ValueError,trace,r,'C01')
        self.assertEqual(trace(r,'C01','research')['incoming'][0][0],'R01')
        self.assertEqual(trace(r,'E01','research')['outgoing'][0][0],'R01')

    def test_malformed(self):
        f=self.folder/'R01.md'
        original=f.read_bytes()
        for a,b in [('3 -> 1','2 -> 1'),('illustrates','typo'),('[[C01]]','[[X]]'),
                    ('id: R01','id: R01\nid: R01'),('layer: api','layer: api\nvisibility: public'),
                    ('pending','approved'),('author: gpt-61','author: other'),('crossing:', 'wrong:')]:
            with self.subTest(a=a):
                f.write_bytes(original)
                self.edit('R01',(a,b))
                self.assertRaises(ValueError,self.runcheck)

    def test_public(self):
        for k in ('C01','E01','R01'):self.promote(k)
        self.assertEqual(len(trace(self.runcheck(),'C01','public')['incoming']),1)
        self.edit('C01',('forty','sixty'))
        self.assertRaisesRegex(ValueError,'stale',self.runcheck)

    def test_private_target(self):
        self.promote('C01','research')
        self.promote('R01')
        self.assertRaisesRegex(ValueError,'proposal endpoint',self.runcheck)
        self.promote('E01')
        self.assertRaisesRegex(ValueError,'private endpoint',self.runcheck)

    def test_gate(self):
        self.promote('C01')
        v=self.votes['C01']
        self.assertRaises(ValueError,graph,self.folder,{})
        v['votes']['demo2']='no'
        self.assertRaisesRegex(ValueError,'disagreement',self.runcheck)
        v.update(ruling_by='david',ruling='approve')
        self.runcheck()
        v['votes']['gpt-61']='yes'
        self.assertRaisesRegex(ValueError,'independent',self.runcheck)
