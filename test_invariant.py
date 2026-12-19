import os
from pathlib import Path
import subprocess
import sys
import tempfile
import json
import unittest
from invariant import HOME, evaluate, analyze, graph, affected, number


class Tests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((HOME/'sample/checks.json').read_text())

    def test_control(self):
        self.assertTrue(all(r['ok'] for r in evaluate(self.data)))

    def test_equal_counts_wrong_members(self):
        self.data['checks'][0]['actual'][0] = 'SKU-07'
        result = evaluate(self.data)[0]
        self.assertFalse(result['ok'])
        self.assertEqual(len(result['notes']), 2)

    def test_duplicate_output(self):
        self.data['checks'][0]['actual'].append('SKU-01')
        self.assertFalse(evaluate(self.data)[0]['ok'])

    def test_duplicate_input(self):
        self.data['checks'] = self.data['checks'][2:3]
        self.data['rows'].append(self.data['rows'][0])
        self.assertEqual(evaluate(self.data)[0]['actual'], 1)

    def test_negative(self):
        self.data['rows'][0]['stock'] = -1
        self.assertFalse(evaluate(self.data)[3]['ok'])

    def test_wrong_total(self):
        self.data['checks'][1]['actual'] += 1
        self.assertFalse(evaluate(self.data)[1]['ok'])

    def test_missing_output(self):
        del self.data['checks'][0]['actual']
        with self.assertRaises(KeyError):
            evaluate(self.data)

    def test_numeric(self):
        for v in (False, float('nan'), '3', None):
            with self.assertRaises(ValueError):
                number(v)

    def test_cycle(self):
        edges, ext, _ = graph({'a.py':'import b, json','b.py':'import a, thirdparty'})
        self.assertEqual(affected(edges, ['b.py']), ['a.py','b.py'])
        self.assertEqual(ext, ['thirdparty'])

    def test_replay(self):
        runs = analyze(HOME/'sample', ['demo-base','demo-broken','demo-fixed'])
        self.assertEqual([h['results'][0]['ok'] for h in runs], [True, False, True])
        self.assertEqual(runs[1]['changed'], ['filters.py'])
        self.assertEqual(runs[1]['affected'], ['capture.py','filters.py','inventory.py','summary.py'])
        self.assertEqual(runs[1]['results'][0]['actual'], 6)


class StructuralTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / 'project'
        self.root.mkdir()
        self.report = self.root.parent / 'review.html'

    def write(self, name, source):
        (self.root / name).write_text(source, encoding='utf8')

    def cli(self, *args):
        return subprocess.run(
            [sys.executable, HOME/'invariant.py', self.root, '-o', self.report, *args],
            capture_output=True, text=True, env=dict(os.environ, PATH=''))

    def test_single_file_without_git_or_capture(self):
        self.write('solo.py', 'raise RuntimeError("must never execute")')
        result = self.cli()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('Missing', result.stdout)
        self.assertNotIn('0 failed', result.stdout)
        self.assertIn('solo.py', self.report.read_text())
        self.assertEqual(os.listdir(self.root), ['solo.py'])

    def test_dependencies_and_cycle(self):
        self.write('a.py', 'import b, c, external_package')
        self.write('b.py', 'import a')
        self.write('c.py', 'import json')
        h, = analyze(self.root, ['working'])
        self.assertEqual(h['edges'], {'a.py': ['b.py', 'c.py'], 'b.py': ['a.py'], 'c.py': []})
        self.assertEqual(h['external'], ['external_package'])
        self.assertEqual((h['evidence'], h['results'], h['rows'], h['diff']), ('Missing', [], [], {}))

    def test_no_python(self):
        result = self.cli()
        self.assertEqual(result.returncode, 2)
        self.assertIn('no Python modules', result.stderr)
        self.assertFalse(self.report.exists())

    def test_strict_missing_keeps_report(self):
        self.write('solo.py', '')
        result = self.cli('--strict')
        self.assertEqual(result.returncode, 2)
        self.assertIn('Missing', result.stderr)
        self.assertTrue(self.report.exists())

    def test_invalid_capture_keeps_structure(self):
        self.write('a.py', 'import b')
        self.write('b.py', '')
        for body in ('{', '{}', '{"rows":[{}],"checks":[{"rule":"unknown"}]}'):
            with self.subTest(body=body):
                self.write('checks.json', body)
                result = self.cli()
                self.assertEqual(result.returncode, 2)
                self.assertIn('Invalid', result.stderr)
                self.assertIn('checks.json', result.stderr)
                self.assertTrue(self.report.exists())
                h, = analyze(self.root, ['working'])
                self.assertEqual(h['edges']['a.py'], ['b.py'])
                self.assertEqual((h['evidence'], h['results']), ('Invalid', []))

    def test_symlinks_are_not_observations(self):
        (self.root/'linked.py').symlink_to(HOME/'sample/catalog.py')
        (self.root/'checks.json').symlink_to(HOME/'sample/checks.json')
        self.write('solo.py', '')
        h, = analyze(self.root, ['working'])
        self.assertEqual(h['edges'], {'solo.py': []})
        self.assertEqual(h['evidence'], 'Invalid')
        self.assertIn('symlink', h['reason'])

    def test_history_without_capture(self):
        # The product root has Python source but no root capture at either commit.
        first, second = analyze(HOME, ['ae789700', '9e139690'])
        self.assertEqual([first['evidence'], second['evidence']], ['Missing', 'Missing'])
        self.assertIn('test_invariant.py', second['changed'])
        self.assertIn('invariant.py', second['affected'])
