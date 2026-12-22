import tempfile, unittest, zipfile
from pathlib import Path
import actions as a

class TestActions(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base=Path(tmp.name).resolve()
        self.root=self.base/'My papers'
        self.sub=self.root/'Chapter 01'
        self.sub.mkdir(parents=True)
        (self.root/'.obsidian').mkdir()
        (self.root/'.obsidian/secret.json').write_text('EXCLUDED')
        self.paper=self.root/'01 God.md'
        self.paper.write_text('---\nid: c1\n---\n# Faith\nTest [[Lost]] #physics')
        self.copy=self.sub/'second.md'
        self.copy.write_bytes(self.paper.read_bytes())
        (self.sub/'test.txt').touch()
        (self.root/'02_API/API_01_X__run').mkdir(parents=True)
        (self.root/'02_API/API_01_X__run/receipt.json').write_text('{}')
    def run_tool(self,k,**opts):
        return a.run_action(k,self.root,**opts)
    def test_all(self):
        before={p:p.read_bytes() for p in self.root.rglob('*') if p.is_file()}
        other=self.base/'second'
        other.mkdir()
        for key in a.TOOLS:
            with self.subTest(key=key):
                run,rows,moves=self.run_tool(key,other=other,replacement='test-')
                self.assertTrue((run/'report.csv').exists())
                if key in a.PLAN:
                    self.assertTrue(moves)
                    self.assertTrue((run/'proposal.csv').exists())
                if key=='links': self.assertTrue({'Missing','Repeated ID'}<={r[0] for r in rows})
                if key=='coverage': self.assertEqual(rows[0][0],'1/16')
                if key=='tags': self.assertEqual(rows[0][0],'#physics')
                if key=='backup':
                    with zipfile.ZipFile(run/'content.zip') as z: self.assertEqual(len(z.namelist()),4)
                self.assertNotIn('secret.json',str(rows)+str(moves))
        self.assertEqual(before,{p:p.read_bytes() for p in self.root.rglob('*') if p.is_file()})
    def test_move_undo(self):
        run,_,moves=self.run_tool('quarantine')
        self.assertEqual(len(moves),1)
        rev=a.apply_reviewed(moves,run)
        self.assertFalse(self.copy.exists())
        self.assertTrue(self.paper.exists())
        a.apply_reviewed(rev,a.new_run(run.parent,'undo'))
        self.assertEqual(self.copy.read_bytes(),self.paper.read_bytes())
    def test_stale_and_collision(self):
        run,_,moves=self.run_tool('move')
        self.copy.write_text('changed')
        with self.assertRaises(ValueError): a.apply_reviewed(moves,run)
        self.assertTrue(self.paper.exists())
        run,_,moves=self.run_tool('replace',replacement='new')
        dst=Path(moves[-1].target)
        dst.write_text('occupied')
        with self.assertRaises(FileExistsError): a.apply_reviewed(moves,run)
        self.assertEqual(dst.read_text(),'occupied')
        self.assertTrue(self.paper.exists())
    def test_boundaries(self):
        with self.assertRaises(ValueError): self.run_tool('snapshot',output=self.sub)
        with self.assertRaises(ValueError): self.run_tool('replace',replacement='../')
        run,_,moves=self.run_tool('move',pattern='*.md')
        self.assertEqual(len(moves),2)
        try: (run/'Files').symlink_to(self.base,target_is_directory=True)
        except OSError: self.skipTest('Cannot create links')
        with self.assertRaises(ValueError): a.apply_reviewed(moves,run)
    def test_watch(self):
        paper=self.paper
        class Stop:
            first=True
            def wait(self,n):
                if not self.first: return True
                self.first=False
                paper.write_text('test')
                return False
        _,rows,_=self.run_tool('watch',stop=Stop())
        self.assertEqual(rows[0][0],'Changed')

if __name__=='__main__': unittest.main()
