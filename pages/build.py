"""Build local Pages files with development-only Playwright and Chromium."""
from pathlib import Path
from shutil import copy
import argparse
from playwright.sync_api import sync_playwright

here = Path(__file__).resolve().parent
root = here.parent
args = argparse.ArgumentParser()
args.add_argument('demo', type=Path)
args.add_argument('history', type=Path)
args.add_argument('destination', type=Path)
options = args.parse_args()
out = options.destination
out.mkdir(parents=True, exist_ok=True)
for name in ('index.html', 'site.css', 'site.js'):
    copy(here/name, out)
for path in (root/'fonts').iterdir():
    copy(path, out)
copy(root/'docs/REAL-WORLD-VALIDATION.md', out/'validation.txt')
copy(options.demo, out/'demo.html')
copy(options.history, out/'self.html')
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path='/usr/bin/chromium')
    page = browser.new_page(offline=True, reduced_motion='reduce', viewport=dict(width=1366, height=768))
    page.set_content(options.demo.read_text())
    page.evaluate('choose(1);document.fonts.ready')
    for opened in (False, True):
        for i in range(3):
            svg = page.evaluate("""([state,i])=>{
              opened=state;split=Number(state);yaw=(i-1)*.38;paint()
              const clone=document.querySelector('.scene svg').cloneNode(true)
              for(const el of [clone,...clone.querySelectorAll('*')]){
                for(const attr of [...el.attributes]){
                  if(attr.name.startsWith('on')||attr.name==='tabindex')el.removeAttribute(attr.name)
                }
              }
              return new XMLSerializer().serializeToString(clone)
            }""", [opened, i])
            (out/f'{"split" if opened else "map"}-{i}.svg').write_text(svg)
    page.evaluate('resetView()')
    for name, action in [
        ('regression','choose(1)'),
        ('impact',"inspect(fileList.indexOf('summary.py'));focusPath('after')"),
        ('stale',"choose(2);document.querySelector('.audit').open=true"),
        ('recovery',"choose(4);document.querySelector('.prior').open=true")
    ]:
        page.evaluate(action)
        page.screenshot(path=out/(name+'.png'))
    browser.close()
