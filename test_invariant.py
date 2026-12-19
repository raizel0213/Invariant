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
