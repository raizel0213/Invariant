"""Generate and verify an isolated synthetic history using only the trusted sample."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from capture_evidence import package
from invariant import HOME, analyze

REFS = ['baseline','regression','stale','recheck','recovery']


def build(root):
    def git(*args):
        subprocess.run(['git','-C',root,'-c','user.name=Invariant Fixture',
                        '-c','user.email=fixture@example.org',*args], check=True)

    def commit(ref, title):
        git('add','.')
        git('commit','-qm','Synthetic · '+title)
        git('tag',ref)

    def observe(ref):
        raw = subprocess.check_output([sys.executable,'-B','-S',root/'capture.py'],cwd=root)
        data = json.loads(raw)
        for rule,key in zip(data['checks'], ['tea','value','identity','stock'], strict=True):
            rule['id'] = key
        body = package(root,json.dumps(data),'Trusted synthetic sample/capture.py',ref)
        (root/'checks.json').write_text(body,encoding='utf8')

    root.mkdir()
    git('init','-q')
    for name in ['billing','capture','catalog','filters','inventory','pricing','summary']:
        p = name+'.py'
        (root/p).write_bytes((HOME/'sample'/p).read_bytes())
    target = root/'filters.py'
    original = target.read_text()
    observe('baseline')
    commit('baseline','Record category-filtered Tea inventory')
    target.write_text(original.replace('r["group"] == group and ', ''))
    observe('regression')
    commit('regression','Drop category condition and capture extra IDs')
    target.write_text(target.read_text()+'\n# Review category constraint before release.\n')
    commit('stale','Edit source without collecting new observations')
    observe('recheck')
    commit('recheck','Recapture and confirm the mismatch on the edited source')
    target.write_text(original)
    observe('recovery')
    commit('recovery','Restore category condition and capture again')


def verify(root, report):
    history = analyze(root,REFS)
    assert [h['evidence'] for h in history] == [
        'Verified pass','Verified failure','Stale','Verified failure','Verified pass']
    assert [h['transitions'][0]['kind'] for h in history[1:]] == [
        'Regression','Stale observation','Stale observation','Recovered']
    assert [h['results'][0]['actual'] for h in history] == [3,6,6,6,3]
    assert history[1]['results'][0]['notes'] == ['Unexpected · SKU-07, SKU-08, SKU-10']
    assert len(history[1]['affected'])==4
    assert all(len(h['edges'])==7 and sum(map(len,h['edges'].values()))==8
               and len(h['rows'])==12 and h['results'][1]['actual']=='5678' for h in history)

    def check(refs, expected, out):
        code = subprocess.run([sys.executable,HOME/'invariant.py',root,'--refs',*refs,
                               '--strict','-o',out]).returncode
        if code != expected or not out.is_file():
            raise RuntimeError(f'{refs}: expected {expected} and HTML, got {code}')

    for i,code in enumerate([0,1,2,1,0],1):
        check(REFS[:i],code,report if i==5 else root.parent/f'phase{i}.html')
    (root/'checks.json').write_text('{')
    check(['working'],2,root.parent/'invalid.html')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('-o',type=Path,default=Path('Invariant-Evidence-Intelligence.html'))
    args = parser.parse_args()
    with TemporaryDirectory() as folder:
        project = Path(folder)/'Synthetic Roastery'
        build(project)
        verify(project,args.o)
