"""Exercise the PR entry point on real divergent Git histories, never importing the target."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from test_evidence import fixture

HOME = Path(__file__).resolve().parent


class PullRequest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / 'subject'
        self.root.mkdir()
        self.output = self.root.parent / 'impact.html'
        self.git('init', '-q', '-b', 'main')

    def git(self, *args):
        return subprocess.check_output([
            'git', '-C', self.root, '-c', 'user.name=Fixture',
            '-c', 'user.email=test@example.org', *args], text=True).strip()

    def commit(self, changes):
        for name, body in changes.items():
            path = self.root / name
            if body is None:
                path.unlink()
            else:
                path.write_text(body)
        self.git('add', '.')
        self.git('commit', '-qm', 'Subject <b> & "title"')
        return self.git('rev-parse', 'HEAD')

    def review(self, base, head, code=0):
        self.output.unlink(missing_ok=True)
        result = subprocess.run([
            sys.executable, '-I', '-S', HOME / 'pr_impact.py', self.root, base, head,
            '-o', self.output], cwd=self.root, capture_output=True, text=True)
        self.assertEqual(result.returncode, code, result)
        return result.stdout

    def runs(self):
        html = self.output.read_text()
        raw = html.split('const data=JSON.parse(')[1]
        return json.loads(json.JSONDecoder().raw_decode(raw)[0])['runs']

    def test_divergent_branches_and_transitive_users(self):
        self.commit({'a.py':'price = 1', 'b.py':'import a', 'c.py':'import b'})
        self.git('branch', 'feature')
        base = self.commit({'base_only.py':''})
        self.git('switch', '-q', 'feature')
        head = self.commit({'a.py':'raise RuntimeError("never import")'})
        self.git('switch', '-q', 'main')
        md = self.review(base, head)
        self.assertIn('Modified (1)', md)
        self.assertIn('Deleted (1)', md)
        self.assertIn('Direct (1)', md)
        self.assertIn('Indirect (1)', md)
        self.assertIn('`a.py` → `b.py` → `c.py`', md)
        self.assertIn('Missing', md)
        self.assertNotIn('Verified pass', md)
        self.assertEqual([r['revision'] for r in self.runs()], [base, head])
        self.assertEqual(self.git('rev-parse', 'HEAD'), base)
        self.assertEqual(self.git('status', '--porcelain'), '')

    def test_move_is_add_delete_with_separate_paths(self):
        base = self.commit({'old.py':'value=1', 'user.py':'import old', 'client.py':'import new'})
        head = self.commit({'old.py':None, 'new.py':'value=1'})
        md = self.review(base, head)
        self.assertIn('Added (1)** · `new.py`', md)
        self.assertIn('Deleted (1)** · `old.py`', md)
        self.assertIn('`old.py` → `user.py`', md)
        self.assertIn('`new.py` → `client.py`', md)
        self.assertNotIn('`new.py` → `user.py`', md)

    def test_documentation_only_and_no_python_anywhere(self):
        base = self.commit({'README.md':'a'})
        head = self.commit({'README.md':'b'})
        self.assertIn('No Python modules', self.review(base, head))
        self.assertEqual(self.runs()[1]['edges'], {})
        base = self.commit({'a.py':''})
        head = self.commit({'README.md':'c'})
        self.assertIn('No Python changes', self.review(base, head))
        self.assertEqual(self.runs()[1]['affected'], [])

    def test_missing_revisions(self):
        sha = self.commit({'a.py':''})
        for base, head in [('0'*40, sha), (sha, '0'*40)]:
            self.assertIn('unavailable', self.review(base, head, 2))
            self.assertFalse(self.output.exists())

    def test_partial_syntax_error_survives(self):
        base = self.commit({'a.py':'', 'other.py':'import a'})
        head = self.commit({'a.py':'def ('})
        md = self.review(base, head, 2)
        self.assertIn('Partial', md)
        self.assertIn('parse error', md)
        self.assertIn('`a.py` → `other.py`', md)
        self.assertTrue(self.runs()[1]['impact']['partial'])

    def test_untrusted_names_and_bounded_summary(self):
        base = self.commit({'a.py':''})
        head = self.commit({'<b>`\n::warning:: &.py':'', **{f'z{i}.py':'' for i in range(500)}})
        md = self.review(base, head)
        self.assertNotIn('<b>', md)
        self.assertNotIn('\n::warning::', md)
        self.assertIn('Added (501)', md)
        self.assertIn('more', md)
        self.assertLess(len(md.encode()), 65536)
        self.assertEqual(len(self.runs()[1]['changed']), 501)

    def test_evidence_states_and_rule_failure(self):
        data = fixture({'a.py':b'x=1'})
        base = self.commit({'a.py':'x=1','checks.json':json.dumps(data)})
        data['checks'][0]['actual'] = 99
        fail = self.commit({'checks.json':json.dumps(data)})
        md = self.review(base, fail)
        self.assertIn('Verified pass', md)
        self.assertIn('Verified failure', md)
        self.assertIn('Regression', md)
        stale = self.commit({'a.py':'x=2'})
        self.assertIn('Stale', self.review(fail, stale))
        missing = self.commit({'checks.json':None})
        self.assertIn('Missing', self.review(stale, missing))
        invalid = self.commit({'checks.json':'{'})
        self.assertIn('Invalid', self.review(missing, invalid, 2))
        self.assertEqual(self.runs()[1]['evaluated'], 0)
