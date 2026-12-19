"""Independent v1 oracles, real Git reads and CLI gates."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import invariant

HOME = Path(__file__).resolve().parent


def fixture(blobs):
    framed = b''.join(len(b).to_bytes(8, 'big') + b
                      for p in sorted(blobs) for b in (p.encode(), blobs[p]))
    return dict(schema_version=1, capture_id='batch1', captured_at='2026-01-01T00:00:00Z',
                producer='tests', source_root='.',
                fingerprint=dict(algorithm='sha256', digest=hashlib.sha256(framed).hexdigest(),
                                 files={k: hashlib.sha256(v).hexdigest() for k,v in blobs.items()}),
                rows=[dict(id='a', x=1, key='X'), dict(id='b', x=2, key='Y')],
                checks=[dict(id='total', name='Total', module='a.py', rule='sum', fields=['x'], actual=3),
                        dict(id='floor', name='Bound', module='a.py', rule='range', field='x', min=1, max=2)])


class Evidence(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)/'project'
        self.root.mkdir()
        self.path = self.root/'checks.json'
        self.blobs = {'a.py':b"raise RuntimeError('never execute')\n", 'b.py':b''}
        for p,b in self.blobs.items():
            (self.root/p).write_bytes(b)
        self.data = fixture(self.blobs)
        self.total, self.bound = self.data['checks']

    def save(self, data):
        self.path.write_text(json.dumps(data))

    def scan(self, *refs, root=None):
        return invariant.analyze(self.root, refs or ['working'], root)[-1]

    def gate(self, ordinary, strict, *refs):
        out = self.root.parent/'report.html'
        for flags, code in [([], ordinary), (['--strict'], strict)]:
            out.unlink(missing_ok=True)
            result = subprocess.run([sys.executable, HOME/'invariant.py', self.root,
                                     '-o', out, *flags, '--refs', *(refs or ['working'])],capture_output=True)
            self.assertEqual(result.returncode, code, result)
            self.assertTrue(out.exists(), result)

    def git(self, *args):
        return subprocess.check_output(['git','-C',self.root,'-c','user.name=Fixture',
                                        '-c','user.email=test@example.org',*args])

    def baseline(self):
        self.git('init','-q')
        self.save(self.data)
        self.git('add','.')
        self.git('commit','-qm','base')

    def test_pass_failure_and_mixed(self):
        self.save(self.data)
        self.assertEqual(self.scan()['evidence'], 'Verified pass')
        self.gate(0,0)
        self.total['actual'] = 4
        self.save(self.data)
        h = self.scan()
        self.assertEqual(h['evidence'], 'Verified failure')
        self.assertEqual([r['status'] for r in h['results']], ['Verified failure','Verified pass'])
        self.gate(0,1)

    def test_invalid(self):
        for key,val in [('schema_version',2),('schema_version',True),('rows',[]),('rows',{}),
                        ('checks',[]),('producer',''),('captured_at','2026-02-31T00:00:00Z'),
                        ('fingerprint',{}),('capture_id',None),('source_root','../src')]:
            with self.subTest(key=key,val=val):
                self.save(dict(self.data,**{key:val}))
                self.assertEqual(self.scan()['evidence'],'Invalid')
        for k in self.data:
            with self.subTest(missing=k):
                self.save({p:v for p,v in self.data.items() if p!=k})
                self.assertEqual(self.scan()['evidence'],'Invalid')
        for raw in ['', '{','{"a":1,"a":2}', 'null']:
            self.path.write_text(raw)
            self.assertEqual(self.scan()['evidence'],'Invalid')
        self.gate(2,2)

    def test_invalid_rules(self):
        for change in [dict(id='floor'),dict(id=''),dict(fields='x'),dict(fields=[]),
                       dict(fields=['missing']),dict(name=1),dict(module='other.py'),
                       dict(actual=False),dict(actual=float('nan')),dict(actual=float('inf')),
                       dict(actual=10**30),dict(actual='3'),dict(rule='other')]:
            with self.subTest(change=change):
                self.save(dict(self.data,checks=[dict(self.total,**change),self.bound]))
                self.assertEqual(self.scan()['evidence'],'Invalid')
        for row in [dict(id='a',x=1),dict(id=''),dict(id=2),dict(id='c')]:
            self.save(dict(self.data,rows=[self.data['rows'][0],row]))
            self.assertEqual(self.scan()['evidence'],'Invalid')
        self.bound['min']=3
        self.save(self.data)
        self.assertEqual(self.scan()['evidence'],'Invalid')
        del self.bound['min'], self.total['actual']
        self.save(self.data)
        self.assertEqual(self.scan()['evidence'],'Invalid')

    def test_filter_and_unique(self):
        self.total.pop('fields')
        self.total.update(rule='filter',where={},below=['x','x'],actual=[])
        self.bound.pop('min')
        self.bound.pop('max')
        self.bound.update(rule='unique',field='key')
        self.save(self.data)
        self.assertEqual(self.scan()['evidence'],'Verified pass')
        self.data['rows'] += [dict(id='c',key='X',x=2),dict(id='d',key='X',x=3)]
        self.total.update(where={'x':1},actual=['b','b'])
        del self.total['below']
        self.save(self.data)
        f,u=self.scan()['results']
        self.assertEqual(f['notes'],['Unexpected · b, b','Missing · a'])
        self.assertEqual(u['actual'],1)
        self.assertIn('d',str(u['notes']))
        del self.total['actual']
        self.save(self.data)
        self.assertEqual(self.scan()['evidence'],'Invalid')

    def test_range_both_sides(self):
        self.bound.update(min=1.2,max=1.8)
        self.save(self.data)
        self.assertEqual(self.scan()['results'][1]['notes'],['Violations · a, b'])

    def test_stale(self):
        self.save(self.data)
        for path,content in [('b.py', b'# change'),('new.py', b''),('a.py',None)]:
            with self.subTest(path=path):
                p=self.root/path
                if content is None:
                    p.unlink()
                else:
                    p.write_bytes(content)
                h=self.scan()
                self.assertEqual(h['evidence'],'Stale')
                self.assertIn(path,h['reason'])
                self.gate(0,2)
                if path in self.blobs:
                    p.write_bytes(self.blobs[path])
                else:
                    p.unlink()

    def test_git_root_encoding_integrity(self):
        for p in ['src/one/a.py','src/two/a.py']:
            self.blobs[p]=b'# coding: latin1\n# \xe9\r\n'
            (self.root/p).parent.mkdir(parents=True)
            (self.root/p).write_bytes(self.blobs[p])
        self.data=fixture(self.blobs)
        self.baseline()
        head=self.git('rev-parse','HEAD')
        for ref in ['HEAD','working','working']:
            self.assertEqual(self.scan(ref,root='.')['evidence'],'Verified pass')
            self.assertEqual(self.scan(ref,root='src')['evidence'],'Stale')
        self.assertEqual(head,self.git('rev-parse','HEAD'))
        self.assertEqual(self.git('status','--porcelain'),b'')

    def test_gaps_and_legacy(self):
        self.assertEqual(self.scan()['evidence'],'Missing')
        self.gate(0,2)
        self.save(dict(rows=self.data['rows'], checks=[{k:v for k,v in self.total.items() if k!='id'}]))
        self.assertEqual(self.scan()['evidence'],'Legacy unverified')
        self.gate(0,2)
        self.assertEqual(invariant.analyze(HOME/'sample',['demo-fixed'])[0]['evidence'],'Legacy unverified')

    def test_history(self):
        self.total['actual']=4
        self.baseline()
        def transition():
            self.save(self.data)
            return self.scan('HEAD','working')['transitions'][0]['kind']
        self.assertEqual(transition(),'Continuing failure')
        self.total.update(actual=3,name='Renamed')
        self.data['rows'].reverse()
        self.assertEqual(transition(),'Recovered')
        self.gate(0,0,'HEAD','working')
        self.total['module']='b.py'
        self.assertEqual(transition(),'Definition changed')
        self.total.update(module='a.py',fields=['x','x'])
        self.assertEqual(transition(),'Definition changed')
        self.total.update(fields=['x'])
        self.data['rows'][0]['x']=1
        self.assertEqual(transition(),'Inputs changed')
        self.path.unlink()
        self.assertEqual(self.scan('HEAD','working')['transitions'][0]['kind'],'Missing observation')

    def test_required_ids_and_precedence(self):
        self.baseline()
        self.total['id']='replacement'
        self.save(self.data)
        kinds={r['kind'] for r in self.scan('HEAD','working')['transitions']}
        self.assertEqual(kinds,{'Removed','Introduced','Continuing pass'})
        self.gate(0,2,'HEAD','working')
        self.total['actual']=4
        self.save(self.data)
        self.gate(0,2,'HEAD','working')
        self.path.write_text('{')
        self.git('commit','-qam','invalid')
        self.save(self.data)
        self.gate(2,2,'HEAD','working')

    def test_regression_and_stale_gap(self):
        self.baseline()
        self.total['actual']=4
        self.save(self.data)
        self.assertEqual(self.scan('HEAD','working')['transitions'][0]['kind'],'Regression')
        (self.root/'b.py').write_text('x=1')
        self.assertEqual(self.scan('HEAD','working')['transitions'][0]['kind'],'Stale observation')
        self.gate(0,0,'working','HEAD')

    def test_capture_helper(self):
        raw=self.root.parent/'fresh.json'
        raw.write_text(json.dumps(dict(rows=self.data['rows'], checks=self.data['checks'])))
        cmd=[sys.executable,HOME/'capture_evidence.py',self.root,raw,'--producer','trusted','--capture-id','batch']
        self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,0)
        saved=self.path.read_bytes()
        self.assertEqual(self.scan()['evidence'],'Verified pass')
        self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,2)
        self.assertEqual(self.path.read_bytes(),saved)

    def test_reject_output_in_project(self):
        dest=self.root/'report.html'
        result=subprocess.run([sys.executable,HOME/'invariant.py',self.root,'-o',dest],capture_output=True)
        self.assertEqual(result.returncode,2)
        self.assertFalse(dest.exists())

    def test_fingerprint_and_json_inconsistency(self):
        self.data['fingerprint']['digest']='0'*64
        self.save(self.data)
        self.assertEqual(self.scan()['evidence'],'Invalid')
        self.data=fixture(self.blobs)
        for raw in ['"actual":3,"actual":3','"actual":3.0000000000000001','"actual":1e-999']:
            self.path.write_text(json.dumps(self.data).replace('"actual": 3',raw))
            self.assertEqual(self.scan()['evidence'],'Invalid')
        self.save(dict(rows=self.data['rows'],checks=self.data['checks']))
        self.assertEqual(self.scan()['evidence'],'Invalid')

    def test_adjacent_gap_and_retained_requirements(self):
        self.baseline()
        self.path.unlink()
        self.git('commit','-qam','gap')
        self.data['checks'].pop()
        self.save(self.data)
        run=self.scan('HEAD~1','HEAD','working')
        self.assertEqual(run['missing_required'],['floor'])
        self.assertEqual(run['transitions'][0]['kind'],'Missing observation')
        self.gate(0,2,'HEAD~1','HEAD','working')
        self.gate(0,0,'HEAD','working')

    def test_helper_rejects_legacy(self):
        cmd=[sys.executable,HOME/'capture_evidence.py',self.root,HOME/'sample/checks.json',
             '--producer','trusted','--capture-id','batch']
        self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,2)
        self.assertFalse(self.path.exists())
