"""Independent path oracles and real local Git snapshots, never imported."""
from pathlib import Path
import subprocess
import tempfile
import unittest

import invariant


class History(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.root = Path(d.name)
        self.git('init', '-q')

    def git(self, *args):
        return subprocess.check_output(['git', '-C', self.root, '-c', 'user.name=Fixture',
            '-c', 'user.email=test@example.org', *args], text=True).strip()

    def commit(self, **changes):
        for name, body in changes.items():
            p = self.root / (name+'.py')
            p.parent.mkdir(parents=True, exist_ok=True)
            if body is None:
                p.unlink()
            else:
                p.write_text(body)
        self.git('add', '.')
        self.git('commit', '-qm', 'test snapshot')
        return self.git('rev-parse','HEAD')

    def test_baseline_and_repeat(self):
        a = self.commit(x='', y='import x')
        runs = invariant.analyze(self.root, [a,a])
        for h in runs:
            self.assertEqual((h['changed'],h['affected'],h['evidence']), ([],[],'Missing'))
        self.assertEqual(runs[0]['impact']['changes'], {'x.py':'unchanged','y.py':'unchanged'})
        self.assertEqual(runs[0]['impact']['relations']['retained'], [])
        self.assertFalse(runs[1]['impact']['phases'])
        self.assertEqual(runs[1]['impact']['previous'], a)

    def test_deletion_relocation_and_determinism(self):
        a = self.commit(old='', consumer='import old', app='import consumer', isolated='')
        b = self.commit(old=None, new='')
        runs = invariant.analyze(self.root, [a,b])
        self.assertEqual(runs, invariant.analyze(self.root,[a,b]))
        h = runs[1]
        self.assertEqual(h['affected'], ['app.py','consumer.py','new.py','old.py'])
        v = h['impact']
        self.assertEqual(v['changes']['old.py'],'deleted')
        self.assertEqual(v['changes']['new.py'],'added')
        self.assertEqual(v['before']['distance'], {'old.py':0,'consumer.py':1,'app.py':2})
        self.assertEqual(v['after']['distance'], {'new.py':0})
        self.assertEqual(v['relations']['removed'], [['consumer.py','old.py']])
        self.assertEqual(v['relations']['retained'], [['app.py','consumer.py']])
        self.assertEqual(v['phases'], ['before','after'])
        self.assertEqual(self.git('rev-parse','HEAD'),b)

    def test_nested_rewire_and_partial(self):
        a = self.commit(**{'p/__init__':'','p/x':'','p/y':'','p/app':'from . import x',
                           'q/__init__':'','q/x':'','main':'import p.app'})
        b = self.commit(**{'p/app':'from . import y'})
        c = self.commit(**{'p/app':'def ('})
        _,h,bad = invariant.analyze(self.root,[a,b,c])
        self.assertEqual(h['affected'], ['main.py','p/app.py'])
        v=h['impact']
        self.assertEqual(v['changes']['p/app.py'],'modified')
        self.assertEqual(v['relations']['removed'],[['p/app.py','p/x.py']])
        self.assertEqual(v['relations']['added'],[['p/app.py','p/y.py']])
        self.assertEqual(v['phases'],['both'])
        self.assertTrue(bad['impact']['partial'])
        self.assertEqual(bad['edges']['p/app.py'],[])

    def test_diamond_cycle_and_multiple_seeds(self):
        a=self.commit(x='import end', b='import x', c='import x', end='import c,b', other='')
        b=self.commit(x='import end\n# edit')
        c=self.commit(x='', other='import end')
        _,h,h2=invariant.analyze(self.root,[a,b,c])
        self.assertEqual(h['affected'],['b.py','c.py','end.py','x.py'])
        trace=h['impact']['after']
        self.assertEqual(trace['stages'],[['x.py'],['b.py','c.py'],['end.py']])
        self.assertEqual(trace['parents']['end.py'],['b.py','c.py'])
        self.assertEqual(h2['impact']['after']['stages'][0],['other.py','x.py'])

    def test_no_hybrid_path(self):
        a=self.commit(a='import b',b='',c='')
        b=self.commit(a='',b='import c',c='# edit')
        old,new=invariant.analyze(self.root,[a,b])
        # Isolate C as the only seed so A and B being edited cannot mask a false path.
        for h, expected in [(old,{'c.py':0}), (new,{'c.py':0,'b.py':1})]:
            self.assertEqual(invariant.trace(h['edges'], ['c.py'])['distance'], expected)
        self.assertEqual(new['impact']['before']['stages'],[['a.py','b.py','c.py']])

    def test_existing_reachability(self):
        self.assertEqual(invariant.affected({'a':['b'],'b':['a'],'c':[]}, ['b']), ['a','b'])

    def test_empty_tree_and_last_deletion(self):
        (self.root/'README').write_text('fixture')
        a=self.commit()
        b=self.commit(first='')
        c=self.commit(first=None)
        runs=invariant.analyze(self.root,[a,b,c])
        self.assertEqual([r['impact']['phases'] for r in runs], [[],['after'],['before']])
        self.assertEqual(runs[2]['affected'],['first.py'])

    def test_sources_and_stages_align(self):
        a=self.commit(a='import b',b='',c='import a',d='')
        b=self.commit(a='import d',b=None,d='# change')
        old,new=invariant.analyze(self.root,[a,b])
        v=new['impact']
        reached=set()
        for name,h in [('before',old),('after',new)]:
            t=v[name]
            for hop,stage in enumerate(t['stages']):
                for user in stage:
                    reached.add(user)
                    self.assertEqual(t['distance'][user],hop)
                    self.assertEqual(bool(t['parents'][user]),hop>0)
                    for parent in t['parents'][user]:
                        self.assertIn(parent,h['edges'][user])
                        self.assertEqual(t['distance'][parent],hop-1)
        self.assertEqual(sorted(reached),new['affected'])
