// Deterministic unit reproduction of an edit arriving during an in-flight save.
import fs from 'node:fs';
import vm from 'node:vm';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, '../../../..');
const source = fs.readFileSync(path.join(root, 'human_validation/review_app/public/app.js'), 'utf8').split('// ---------------------------------------------------------------- timing:')[0];
let release, savedRequest, indicator;
const store = new Map();
const context = vm.createContext({
  URLSearchParams, location: {search:'?r=automation-test-only'},
  document: { querySelector: (selector) => selector === '#savestate' ? {
    set textContent(v) { indicator = v; }, classList: {toggle(){}}
  } : null },
  localStorage: { setItem(k,v){store.set(k,v)},getItem(k){return store.get(k)} },
  setTimeout(){return 1}, clearTimeout(){},
  fetch: (_url, opts) => { savedRequest = JSON.parse(opts.body); return new Promise(resolve => {
    release = () => resolve({ok:true,json:async()=>({complete:false})});
  }); },
});
vm.runInContext(source + '\nglobalThis.audit = {S, emptyAnswer, flush, queueSave};', context);
const {S, emptyAnswer, flush, queueSave} = context.audit;
S.data = {submitted:false};
S.answers.test = {payload:emptyAnswer(),complete:false,seconds:0};
S.answers.test.payload.natural.A = 1;
S.pending.add('test');
const saving = flush();
S.answers.test.payload.natural.A = 5;
queueSave('test');
release(); await saving;
const result = {scenario:'Edit 1→5 while first request awaits response',
  persisted_value:savedRequest.payload.natural.A, browser_value:S.answers.test.payload.natural.A,
  remaining_pending:[...S.pending], displayed_save_state:indicator,
  lost_edit_reproduced:savedRequest.payload.natural.A !== S.answers.test.payload.natural.A && S.pending.size===0};
fs.writeFileSync(path.join(here,'autosave_result.json'),JSON.stringify(result,null,2)+'\n');
console.log(JSON.stringify(result));
