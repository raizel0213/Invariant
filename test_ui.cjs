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
for(const action of ['tab=1;render()', 'tab=2;render()', 'tab=3;render()', 'tab=0;choose(2)', 'download()'])
 vm.runInContext(action,ctx);
assert.doesNotMatch(app.innerHTML,/Unexpected ·/);
assert.match(app.innerHTML,/All checks passed/);
contents.text().then(s=>{assert.match(s,/Tea replenishment — PASS/); console.log('Dashboard logic and export passed')});
