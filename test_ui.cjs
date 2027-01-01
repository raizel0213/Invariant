// Exercise the generated report logic without browser dependencies.
const fs = require('node:fs'), vm = require('node:vm'), assert = require('node:assert/strict');
const code = fs.readFileSync('Invariant.html','utf8').split('<script>')[1].split('</script>')[0];
const app = {};
let contents;
const ctx = vm.createContext({
 document:{getElementById:()=>app,createElement:()=>({click(){}})},
 URL:{createObjectURL(blob){contents=blob}},Blob,setTimeout(){}
});
vm.runInContext(code,ctx);
assert.match(app.innerHTML,/Unexpected · SKU-07, SKU-08, SKU-10/);
assert.match(app.innerHTML,/MODIFIED/);
assert.match(app.innerHTML,/SKU-10/);
vm.runInContext('pick(1);tab=2;render()',ctx);
assert.match(app.innerHTML,/Inventory value/);
vm.runInContext('choose(1);tab=0;render()',ctx);
for(const action of ['tab=1;render()', 'tab=2;render()', 'tab=3;render()', 'tab=0;choose(2)', 'download()'])
 vm.runInContext(action,ctx);
assert.doesNotMatch(app.innerHTML,/Unexpected ·/);
assert.match(app.innerHTML,/Legacy unverified/);
assert.doesNotMatch(app.innerHTML,/All checks passed|ALL PASSED|class="ring"/);
contents.text().then(s=>{assert.match(s,/Tea replenishment — Legacy unverified/); console.log('Dashboard logic and export passed')});

// Exercise the same camera math and state transitions used in the offline file.
const world = {};
ctx.document.getElementById = id => id==='world'? world : app;
const execute=source=>vm.runInContext(source,ctx);
execute('choose(1);paint()');
const home=world.innerHTML;
assert.equal(home.match(/class="node"/g).length,7);
execute('yaw=.41;tilt=.7;paint()');
assert.notEqual(world.innerHTML,home);
assert.doesNotMatch(world.innerHTML,/NaN|Infinity/);
execute('magnify(10)');
assert.equal(execute('zoom'),2.25);
execute('resetView();paint()');
assert.equal(world.innerHTML,home);
execute('flat=true;resetView();paint()');
assert.doesNotMatch(world.innerHTML,/polygon/);
execute("flat=false;inspect(fileList.indexOf('filters.py'))");
assert.match(app.innerHTML,/Used by &nbsp; inventory.py/);
execute("window={innerWidth:390};resetView()");
assert.match(app.innerHTML,/viewBox="0 0 600 720"/);
for(let j=0;j<16;j++){
 execute('yaw+=Math.PI/8;paint()');
 assert.equal(world.innerHTML.match(/class="node"/g).length,7);
 assert.doesNotMatch(world.innerHTML,/NaN|Infinity/);
}
console.log('Camera, module selection, flat mode and mobile projection passed');

execute("window.innerWidth=1366;choose(1);resetView()")
assert.equal(execute("JSON.stringify([...levels(run())])"),JSON.stringify([['filters.py',0],['inventory.py',1],['summary.py',2],['capture.py',3]]))
execute('toggleReplay();animateScene(70)')
assert.ok(execute('playing&&replay>0'))
execute('toggleReplay();scrub(.5)')
assert.match(world.innerHTML,/r="23"/)
assert.equal(execute('playing'),false)
execute('scrub(2.2)')
assert.match(execute('stage(run())'),/summary.py/)
execute('toggleReplay();for(let t=140;t<4000;t+=70)animateScene(t)')
assert.equal(execute('playing'),false)
assert.equal(execute('replay'),4)
execute('explode();for(let t=4100;t<5100;t+=70)animateScene(t)')
assert.match(world.innerHTML,/rotate\(-20\)/)
execute('explode();for(let t=5200;t<6200;t+=70)animateScene(t)')
assert.equal(execute('split'),0)
execute('resetView();paint()')
assert.equal(world.innerHTML,home)
execute('choose(0);toggleReplay()')
assert.equal(execute('playing'),false)
console.log('Replay, scrub, exploded view, reset and no-change control passed')

// Exercise empty selections independently of the CLI using the real demo graph.
execute(`data.runs.push({...run(),ref:'source',results:[],rows:[],evidence:'Missing',
 reason:'No checks.json found',external:['mailclient']});choose(3);paint()`)
assert.match(app.innerHTML,/Structural Analysis/)
assert.match(app.innerHTML,/Missing/)
assert.match(app.innerHTML,/Local dependencies<\/small><strong>8</)
assert.match(app.innerHTML,/checks.json/)
assert.doesNotMatch(app.innerHTML,/ALL PASSED|NaN|class="ring"|Inspect inputs/)
assert.match(app.innerHTML,/disabled[^>]*>.*Data<\/button>/)
execute("inspect(fileList.indexOf('filters.py'))")
assert.match(app.innerHTML,/inventory.py/)
execute('tab=3;render()')
assert.match(app.innerHTML,/mailclient/)
execute('tab=1;render();tab=0;render();download()')
contents.text().then(s=>{
 assert.match(s,/Structural Analysis/)
 assert.match(s,/Missing/)
 assert.match(s,/inventory.py.*filters.py/)
 assert.match(s,/mailclient/)
 assert.doesNotMatch(s,/PASS|FAIL/)
 console.log('Structural dashboard and Markdown passed')
})
execute("Object.assign(run(),{evidence:'Invalid',reason:'<bad>'});render()")
assert.match(app.innerHTML,/Invalid/)
assert.match(app.innerHTML,/&lt;bad&gt;/)
execute('choose(2)')
assert.match(app.innerHTML,/Evidence inspector/)

execute("choose(1);inspect(fileList.indexOf('inventory.py'))")
assert.match(app.innerHTML,/inventory.py:2/)
assert.match(app.innerHTML,/from filters import low_stock/)
assert.match(app.innerHTML,/absolute local/)
execute("tab=3;render()")
assert.match(app.innerHTML,/stdlib/)
execute("download()")
contents.text().then(s=>assert.match(s,/inventory.py:2/))
const labels=execute("[...moduleLabels({},['east/verylongpackage/service.py','west/verylongpackage/service.py']).values()]")
assert.equal(new Set(labels).size,2)
console.log('Import provenance and distinct package labels passed')

execute("tab=0;choose(2)")
assert.equal(execute("run().impact.after.distance['capture.py']"),3)
execute("inspect(fileList.indexOf('capture.py'))")
assert.match(app.innerHTML,/Focus path/)
assert.match(app.innerHTML,/from filters import low_stock/)
execute("focusPath('after');toggleReplay();choose(0)")
assert.equal(execute("playing||replay!==-1||!!pathFocus||!!focusFile"),false)
execute("choose(2);setMotion('off');toggleReplay()")
assert.equal(execute('playing'),false)
assert.equal(execute('replay'),4)
console.log('Historical stages, path inspection and motion-off passed')

// A removed import may be traversed only during the previous phase.
execute(`setMotion('full')
const source=data.runs[2], deleted='filters.py'
const remaining=Object.fromEntries(Object.entries(source.edges)
 .filter(([n])=>n!==deleted).map(([n,deps])=>[n,deps.filter(d=>d!==deleted)]))
data.runs.push({...source,ref:'deleted',edges:remaining,results:[],imports:[],impact:{
 ...source.impact,changes:{...source.impact.changes,[deleted]:'deleted'},
 relations:{removed:[['inventory.py',deleted]],added:[],retained:[]},
 after:{stages:[],parents:{},distance:{}},phases:['before']
}})
choose(4)`)
// Use an adjacent previous snapshot with the original graph.
assert.equal(execute("fileList.length"),7)
assert.equal(execute("frames.length"),4)
execute("inspect(fileList.indexOf('filters.py'))")
assert.match(app.innerHTML,/Historical module/)
execute("inspect(fileList.indexOf('capture.py'));focusPath('before')")
assert.equal(execute("pathFocus.nodes.join(',')"),'filters.py,inventory.py,summary.py,capture.py')
execute("switchSide('after')")
assert.equal(execute("fileList.includes('filters.py')||frames.length>0"),false)
execute("switchSide('before');toggleReplay();scrub(.5)")
assert.match(world.innerHTML,/data-change="removed"/)
assert.match(world.innerHTML,/r="23"/)
execute("choose(0);paint()")
assert.doesNotMatch(world.innerHTML,/r="23"/)
console.log('Deleted module, snapshot filters and canceled replay passed')

if(process.argv[2]){
 const script=fs.readFileSync(process.argv[2],'utf8').split('<script>')[1].split('</script>')[0]
 const fixture=vm.createContext({document:ctx.document,URL:ctx.URL,Blob,setTimeout(){}})
 vm.runInContext(script,fixture)
 for(const [i,label,transition] of [[0,'Verified pass','baseline'],[1,'Verified failure','Regression'],
    [2,'Stale','Stale observation'],[3,'Verified failure','Stale observation'],[4,'Verified pass','Recovered']]){
  vm.runInContext('choose('+i+');download()',fixture)
  assert.ok(app.innerHTML.includes(label)&&app.innerHTML.includes(transition))
  if(i===2)assert.doesNotMatch(app.innerHTML,/class="ring"/)
  contents.text().then(s=>{
   assert.ok(s.includes('Business evidence — '+label)&&s.includes(transition))
   if(i===1)assert.ok(s.includes('SKU-10')&&s.includes('expected 3, actual 6'))
   if(i===2)assert.ok(s.includes('Modified · filters.py'))
  })
 }
 console.log('Matched and stale evidence dashboard scenarios rendered')
}

execute("choose(4)")
assert.equal(execute("matchesFor('FILTERS').join()"),'filters.py')
execute("switchSide('after')")
assert.equal(execute("matchesFor('filters').length"),0)
assert.equal(execute("matchesFor('   ').length"),0)
assert.equal(execute("fileList=['src/parcel/orders/service.py','src/parcel/delivery/service.py'];matchesFor('orders.service').join()"),'src/parcel/orders/service.py')
execute("choose(1);setMotion('reduce');toggleReplay()")
assert.equal(execute("!playing&&reduced&&replay===frames.length"),true)
assert.match(execute('stage(run())'),/complete · 4 affected/)
execute("resetView();setMotion('full')")
assert.equal(execute('zoom===1&&yaw===0&&!focusFile&&!playing&&!reduced'),true)
console.log('Snapshot search, qualified names, reduced motion and completion passed')

// A documents-only PR can have zero modules on both sides.
execute(`const emptyTrace={stages:[],parents:{},distance:{}}
const emptyRun={...source,edges:{},results:[],imports:[],diff:{},changed:[],affected:[],
 evidence:'Missing',impact:{...source.impact,changes:{},before:emptyTrace,after:emptyTrace,
 relations:{added:[],removed:[],retained:[]},phases:[]}}
data.runs.push(emptyRun,emptyRun)
choose(data.runs.length-1)`)
assert.match(app.innerHTML,/No Python modules in this view/)
assert.equal(execute('frames.length'),0)
execute('tab=1;render()')
assert.match(app.innerHTML,/No Python changes detected/)
console.log('Empty comparison and unchanged Python controls passed')
