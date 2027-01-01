"""Exercise a local build under its Pages prefix without external network access."""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

site, shots = map(Path, sys.argv[1:])
shots.mkdir(exist_ok=True)
base = 'https://example.test/Invariant/'
errors = []

def local(route):
    url = route.request.url
    path = site/url.removeprefix(base)
    if url.startswith(base) and path.is_file():
        route.fulfill(path=path)
    else:
        errors.append(url)
        route.abort()

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path='/usr/bin/chromium')
    for width,height in [(1366,768),(390,844),(768,1024),(1280,720),(1920,1080)]:
        p = browser.new_page(viewport=dict(width=width,height=height),reduced_motion='reduce')
        p.set_default_timeout(12000)
        p.on('pageerror',lambda err:errors.append(str(err)))
        p.route('**/*',local)
        def shot(name):
            assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'),(width,name)
            p.screenshot(path=shots/f'{width}-{name}.png',full_page=True)
        def check(expression):
            assert p.evaluate(expression),(width,expression,errors)
        p.goto(base+'index.html')
        p.evaluate('document.fonts.ready')
        shot('landing')
        if width<760:
            p.click('#menu')
            assert p.locator('nav').is_visible()
            p.click('[href="#case"]')
        check("document.body.classList.contains('still')")
        for item in ['#left','#right','#split','#motion','#motion']:
            p.click(item)
            p.evaluate('document.querySelector("#map").decode()')
        for button in p.locator('.steps button').all():
            button.click()
            p.evaluate("document.querySelector('.screen').decode()")
        check("""[...document.links].every(a=>a.hash?document.querySelector(a.hash):a.href.startsWith('https://github.com/')||['demo.html','self.html','validation.txt'].includes(a.getAttribute('href')))""")
        p.click('.cta')
        p.wait_for_url(base+'demo.html')
        p.evaluate('choose(1);document.fonts.ready')
        shot('dashboard')
        if width==1366:
            p.locator('.scene').screenshot(path=shots/'graph.png')
        check('reduced&&canWalk')
        check("""(()=>{
          const labels=[...document.querySelectorAll('#world rect[rx="7"]')]
            .filter(r=>getComputedStyle(r).visibility!=='hidden').map(r=>r.getBoundingClientRect())
          return labels.length===7&&labels.every((a,i)=>labels.slice(i+1).every(b=>
            a.right<=b.left||b.right<=a.left||a.bottom<=b.top||b.bottom<=a.top))
        })()""")
        p.evaluate('yaw=.32;paint()')
        for _ in range(2):
            p.click('.expandBtn')
            check('expanded')
            p.keyboard.press('Control+k')
            check("document.activeElement.id==='findModule'&&getComputedStyle(document.activeElement).outlineStyle==='solid'")
            p.keyboard.type('summary')
            p.keyboard.press('Enter')
            check("focusFile==='summary.py' && document.body.classList.contains('showInspector')")
            p.click('.drawer')
            p.evaluate('yaw=.1;paint()')
            if not _: shot('expanded')
            p.keyboard.press('Escape')
            check("!expanded&&yaw===.32&&!focusFile")
        p.click('#commands')
        if width==1366: shot('palette')
        p.keyboard.press('ArrowDown')
        check('activeChoice===1')
        p.keyboard.press('Escape')
        check("document.activeElement.id==='commands'")
        p.keyboard.press('Control+Shift+p')
        p.fill('#query','explode')
        p.keyboard.press('Enter')
        check('split===1')
        if width==1366: shot('exploded')
        p.evaluate('resetView()')
        check("!document.querySelector('#palette').open")
        p.click('#walk')
        p.click('#advance')
        p.click('#previous')
        check('tour.step===0')
        for i in range(1,8):
            p.click('#advance')
            check(f'tour.step==={i}')
            if i==2:
                check('run().results[selected].actual===6')
                if width==1366: shot('guide')
            if i==4:
                check('replay===frames.length')
                p.evaluate('scrub(1.5)')
                if width==1366: shot('replay')
            if i==5:
                check("run().evidence==='Stale'")
                if width==1366: shot('inspector')
        with p.expect_download() as event:
            p.click('#tourExport')
        assert 'Recovered' in event.value.path().read_text()
        p.click('#advance')
        check('!tour&&idx===1')
        p.click('#walk')
        p.get_by_text('Skip to export',exact=True).click()
        check('idx===4')
        p.keyboard.press('Escape')
        check('idx===1')
        if width==1366:
            p.evaluate("setMotion('full');toggleReplay()")
            check("playing")
            p.click('#commands')
            p.fill('#query','Pause replay')
            p.keyboard.press('Enter')
            check("!playing")
            p.evaluate("glide(true);magnify(.1)")
            check("cameraFrame===0")
            p.evaluate("setMotion('off');toggleReplay()")
            check("!playing&&replay===frames.length")
        p.goto(base+'self.html')
        check("!canWalk&&data.runs.length===6&&document.querySelector('#walk').hidden")
        p.click('#commands')
        p.fill('#query','evidence.py')
        p.keyboard.press('Enter')
        check("focusFile.endsWith('evidence.py')")
        assert not errors,errors
        print(width,'passed',flush=True)
        p.close()
    browser.close()
