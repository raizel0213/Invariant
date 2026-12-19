"""Hand-written dependency oracles. Fixture sources are data only."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from invariant import HOME, analyze, graph


class ResolverTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / 'project'
        self.root.mkdir()

    def write(self, files):
        for path, body in files.items():
            target = self.root / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(body if isinstance(body, bytes) else body.encode())

    def scan(self, **kwargs):
        return analyze(self.root, ['working'], **kwargs)[0]

    def test_absolute_alias_and_symbols(self):
        files = {'shop/__init__.py': '', 'shop/core.py': '', 'core.py': '', 'compute.py': ''}
        for stmt, expected in [
            ('import shop.core', ['shop/core.py']),
            ('import shop.core as api', ['shop/core.py']),
            ('from shop import core as api', ['shop/__init__.py', 'shop/core.py']),
            ('from shop.core import compute', ['shop/core.py']),
            ('import shop', ['shop/__init__.py']),
        ]:
            with self.subTest(stmt=stmt):
                edges, ext, warns = graph({**files, 'main.py': stmt})
                self.assertEqual((edges['main.py'], ext, warns), (expected, [], []))

    def test_relative_identity(self):
        for prefix in ('', 'src/'):
            files = {prefix+p: '' for p in ('shop/__init__.py', 'shop/orders/__init__.py',
                     'shop/orders/model.py', 'shop/shared/__init__.py', 'shop/shared/model.py',
                     'shop/shared/utility.py', 'model.py')}
            for stmt, expected in [
                ('from . import model', ['shop/orders/model.py']),
                ('from .model import Item', ['shop/orders/model.py']),
                ('from ..shared import utility', ['shop/shared/__init__.py', 'shop/shared/utility.py']),
                ('import shop.shared.model', ['shop/shared/model.py']),
            ]:
                with self.subTest(prefix=prefix, stmt=stmt):
                    here = prefix+'shop/orders/api.py'
                    edges, ext, warns = graph({**files, here: stmt})
                    self.assertEqual((edges[here], ext, warns), ([prefix+p for p in expected], [], []))

    def test_package_initializer_and_cycle(self):
        self.write({'a/__init__.py':'from . import b', 'a/b.py':'import a\nimport a',
                    'empty/__init__.py':'', 'main.py':'import empty'})
        h = self.scan()
        self.assertEqual(h['edges'], {'a/__init__.py':['a/b.py'], 'a/b.py':['a/__init__.py'],
                                     'empty/__init__.py':[], 'main.py':['empty/__init__.py']})
        self.assertFalse(h['warnings'])

    def test_provenance_and_conditional(self):
        self.write({'app.py': 'from typing import TYPE_CHECKING\nif TYPE_CHECKING:\n import api as x\n'
                    'if False:\n from api import *\nimport vendor.client\n__import__(name)\n'
                    'import importlib as il\nil.import_module("api")', 'api.py':''})
        h = self.scan()
        self.assertEqual(h['edges']['app.py'], ['api.py'])
        self.assertEqual(h['external'], ['vendor'])
        self.assertEqual([(d['line'],d['category']) for d in h['imports']], [
            (1,'stdlib'), (3,'absolute local'), (5,'absolute local'), (5,'star'),
            (6,'external candidate'), (7,'dynamic'), (8,'stdlib'), (9,'dynamic')])
        self.assertEqual(h['imports'][1], dict(source='app.py', target='api.py', line=3,
                                              statement='import api as x', category='absolute local'))

    def test_missing_local_and_beyond_root(self):
        self.write({'pkg/__init__.py':'', 'pkg/a.py':'from . import absent\nfrom .. import b\n'
                    'import pkg.absent\nfrom .bad import x', 'absent.py':'', 'b.py':''})
        h = self.scan()
        self.assertEqual(h['external'], [])
        self.assertEqual(h['edges']['pkg/a.py'], [])
        self.assertEqual([d['category'] for d in h['imports']],
                         ['unresolved relative','unresolved relative','unresolved local','unresolved relative'])

    def test_collision(self):
        files = {'thing.py':'', 'thing/__init__.py':'', 'main.py':'import thing'}
        edges, _, warnings = graph(files)
        self.assertEqual(edges['main.py'], [])
        self.assertIn('ambiguous', str(warnings))
        self.assertEqual(graph(files), graph(dict(reversed(list(files.items())))))

    def test_mixed_roots(self):
        self.write({'lib.py':'', 'src/lib.py':'', 'entry.py':'import lib'})
        h = self.scan()
        self.assertEqual(h['edges']['entry.py'], [])
        self.assertIn('ambiguous', str(h['warnings']))
        for root, target in [('.', 'lib.py'), ('src', 'src/lib.py')]:
            self.assertEqual(self.scan(source_root=root)['edges']['entry.py'], [target])
        with self.assertRaises(ValueError):
            self.scan(source_root='../outside')

    def test_parse_error_partial_report(self):
        self.write({'bad.py':'def broken(:', 'app.py':'import good', 'good.py':'',
                    'bad_encoding.py':b'# coding: unknown_codec\n'})
        out = self.root.parent/'out.html'
        cmd = subprocess.run([sys.executable, HOME/'invariant.py',self.root,'-o',out],capture_output=True,text=True)
        self.assertEqual(cmd.returncode, 2)
        self.assertIn('bad.py:1', cmd.stderr)
        self.assertTrue(out.exists())
        h = self.scan()
        self.assertEqual(h['edges']['app.py'], ['good.py'])
        self.assertEqual(sum(d['category']=='parse error' for d in h['imports']), 2)

    def test_git_disk_parity_encoding_and_symlinks(self):
        self.write({'src/p/__init__.py':'', 'src/p/model.py':'raise RuntimeError()',
                    'src/p/main.py':b'# coding: latin-1\n# caf\xe9\nfrom . import model',
                    'venv/ignored.py':'', '.hidden.py':''})
        (self.root/'link.py').symlink_to(HOME/'invariant.py')
        (self.root/'outside').symlink_to(HOME/'sample',target_is_directory=True)
        for args in [('init','-q'), ('add','.'), ('-c','user.name=Test','-c','user.email=test@example.org',
                                                 'commit','-qm','fixture')]:
            subprocess.run(['git','-C',self.root,*args],check=True)
        before = {p:p.read_bytes() for p in self.root.rglob('*.py') if not p.is_symlink()}
        old, new = analyze(self.root, ['HEAD','working'])
        self.assertEqual(new['edges'], {'src/p/__init__.py':[], 'src/p/model.py':[],
                                        'src/p/main.py':['src/p/model.py']})
        for key in ('edges','imports','warnings','external'):
            self.assertEqual(old[key], new[key])
        self.assertEqual(new['changed'], [])
        self.assertEqual(before, {p:p.read_bytes() for p in self.root.rglob('*.py') if not p.is_symlink()})

    def test_dynamic_and_namespace_do_not_guess(self):
        self.write({'app.py':'from importlib import import_module as load\nload("local")\n'
                    'import ns.local\nfrom ns import local', 'ns/local.py':'', 'local.py':''})
        h = self.scan()
        self.assertEqual(h['edges']['app.py'], [])
        self.assertEqual([r['category'] for r in h['imports']],
                         ['stdlib','dynamic','unsupported namespace','unsupported namespace'])

    def test_statement_boundaries_and_repeatability(self):
        self.write({'main.py':"value = 'é'; from api import (\n    first, second\n)  # private\nimport api",
                    'api.py':'', 'first.py':''})
        h = self.scan()
        self.assertEqual(h, self.scan())
        self.assertEqual(h['edges']['main.py'], ['api.py'])
        self.assertEqual(h['imports'][0]['statement'], 'from api import (\n    first, second\n)')
        self.assertEqual([d['line'] for d in h['imports']], [1,4])
