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
assert.match(app.innerHTML,/CHANGED/);
assert.match(app.innerHTML,/SKU-10/);
vm.runInContext('pick(1);tab=2;render()',ctx);
assert.match(app.innerHTML,/Inventory value/);
vm.runInContext('choose(1);tab=0;render()',ctx);
for(const action of ['tab=1;render()', 'tab=2;render()', 'tab=3;render()', 'tab=0;choose(2)', 'download()'])
 vm.runInContext(action,ctx);
assert.doesNotMatch(app.innerHTML,/Unexpected ·/);
assert.match(app.innerHTML,/All checks passed/);
contents.text().then(s=>{assert.match(s,/Tea replenishment — PASS/); console.log('Dashboard logic and export passed')});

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
