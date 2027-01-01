"""Exercise the PR entry point on real divergent Git histories, never importing the target."""
import json
import os
import re
import shutil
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
        self.assertIn('1 warning. Some paths may be missing.', md)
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

    def test_fork_template_permissions_and_inputs(self):
        workflow = (HOME / 'examples/pr-impact.yml').read_text()
        self.assertIn('on: pull_request\npermissions:\n  contents: read\n', workflow)
        self.assertIn('ref: ${{ github.event.pull_request.base.sha }}', workflow)
        self.assertIn('persist-credentials: false', workflow)
        self.assertIn('HEAD_SHA: ${{ github.event.pull_request.head.sha }}', workflow)
        self.assertIn('BASE_SHA: ${{ github.event.pull_request.base.sha }}', workflow)
        self.assertIn('python3 -I -S base/.github/invariant/pr_impact.py', workflow)
        self.assertIn('>> "$GITHUB_STEP_SUMMARY"', workflow)
        self.assertIn("steps.review.outcome == 'failure'", workflow)
        self.assertIn('path: ${{ runner.temp }}/Invariant-PR.html', workflow)
        self.assertNotRegex(workflow, r'pull_request_target|secrets\.|: write|git checkout|git switch')
        self.assertEqual(re.findall(r'uses: (.+?)@[a-f0-9]{40}', workflow),
                         ['actions/checkout', 'actions/setup-python', 'actions/upload-artifact'])
        self.assertEqual(workflow.count('uses:'), 3)

    def test_fork_fetch_pins_event_and_runs_only_base_tooling(self):
        vendor = self.root / '.github/invariant'
        vendor.mkdir(parents=True)
        for name in ('pr_impact.py', 'invariant.py', 'impact.py', 'evidence.py',
                     'import_resolver.py', 'view.html.in'):
            shutil.copy(HOME / name, vendor)
        shutil.copytree(HOME / 'fonts', vendor / 'fonts')
        base = self.commit({'rate.py':'price=1', 'bill.py':'import rate', 'app.py':'import bill'})
        self.git('switch', '-qc', 'contributor')
        head = self.commit({'rate.py':'raise RuntimeError("do not run")',
                            '.github/invariant/pr_impact.py':'raise RuntimeError("wrong tool")'})
        self.git('update-ref', 'refs/pull/42/head', head)
        runner = self.root.parent / 'runner'
        runner.mkdir()
        subprocess.run(['git', 'clone', '-qb', 'main', '--depth=1', self.root.as_uri(), 'base'],
                       cwd=runner, check=True)
        summary = runner / 'summary.md'
        env = dict(os.environ, BASE_SHA=base, HEAD_SHA=head, PR_NUMBER='42',
                   GITHUB_STEP_SUMMARY=str(summary), RUNNER_TEMP=str(runner))
        # Execute the template's literal Bash blocks using the same fail-fast semantics.
        workflow = (HOME / 'examples/pr-impact.yml').read_text()
        fetch, review = re.findall(r'run: \|\n((?:          [^\n]+\n)+)', workflow)
        for block in (fetch, review):
            self.assertNotIn('${{', block)
            subprocess.run(['bash', '-eo', 'pipefail', '-c', block], env=env, cwd=runner,
                           check=True, capture_output=True)
        self.assertIn('`rate.py` → `bill.py` → `app.py`', summary.read_text())
        self.output = runner / 'Invariant-PR.html'
        self.assertEqual([h['revision'] for h in self.runs()], [base, head])
        self.assertEqual((runner/'base/rate.py').read_text(), 'price=1')

        # A synchronize event can move the pull ref between scheduling and fetch.
        self.git('update-ref', 'refs/pull/42/head', self.commit({'rate.py':'price=3'}))
        moved = subprocess.run(['bash', '-eo', 'pipefail', '-c', fetch],
                               cwd=runner, env=env, capture_output=True)
        self.assertNotEqual(moved.returncode, 0)

    def test_rev_names_and_warnings_without_a_parse_failure(self):
        self.commit({'a.py':'import os'})
        self.git('switch', '-qc', 'working')
        self.commit({'a.py':'__import__("os")'})
        (self.root / 'a.py').write_text('def (')
        md = self.review('main', 'working')
        self.assertIn('Partial analysis', md)
        self.assertIn('dynamic', md)
        self.assertNotIn('parse error', md)
        self.assertEqual(self.runs()[1]['revision'], self.git('rev-parse', 'HEAD'))

    def test_rule_removed_and_invalid_base(self):
        data = fixture({'a.py':b'x=1'})
        invalid = self.commit({'a.py':'x=1', 'checks.json':'{'})
        complete = self.commit({'checks.json':json.dumps(data)})
        self.assertIn('Invalid', self.review(invalid, complete, 2))
        data['checks'].pop()
        head = self.commit({'checks.json':json.dumps(data)})
        self.assertIn('Missing previously verified rules · `floor`', self.review(complete, head))

    def test_unverified_legacy_is_not_a_verified_result(self):
        base = self.commit({'a.py':'x=1'})
        legacy = dict(rows=[dict(id='a', x=1)],
                      checks=[dict(name='Bound', module='a.py', rule='range', field='x', min=0)])
        head = self.commit({'checks.json':json.dumps(legacy)})
        md = self.review(base, head)
        self.assertIn('Legacy unverified', md)
        self.assertNotIn('Verified pass', md)
