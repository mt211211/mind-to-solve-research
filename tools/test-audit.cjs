const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const root=fs.existsSync(path.join(__dirname,'../dist'))?path.join(__dirname,'../dist'):path.join(__dirname,'..');
const core=require(path.join(root,'agent-core.js')),contract=JSON.parse(fs.readFileSync(path.join(root,'data/agent-contract.json')));
const scope=contract.evidence.claim_scope;
assert.deepEqual(core.validateScope(scope,{species:'human'}),[]);
assert(core.validateScope({...scope,claim_type:'causal_effect',endpoint:'retained_broad',preparation:'ex_vivo_human'},{species:'human'}).length);
assert(core.validateScope({...scope,measurement:'direct',modality:'diffusion MRI'},{species:'human',layer:'synapse'}).length);
assert.equal(core.validateScope({...scope,claim_type:'model_prediction',endpoint:'retained_broad',preparation:'computational'},{species:'computational'}).length,0);
assert(core.validateScope({...scope,sample_units:''},{species:'human'}).length);
// Exercise the actual loader with a rate-limited API, not a fake successful request.
(async()=>{const fixture={schema_version:1,evidence:[],work:[],reviews:[],contributors:[]};let requests=[];const context={AbortController,setTimeout,clearTimeout,Date,fetch:async url=>{requests.push(url);return url.startsWith('https:')?{ok:false,status:403}:{ok:true,json:async()=>fixture}}};vm.runInNewContext(fs.readFileSync(path.join(root,'agent-state-loader.js'),'utf8'),context);const result=await context.MTSAgents.load();assert.equal(result.live,false);assert.equal(requests.length,2);assert.equal(requests[1],'data/agent-state.json');await context.MTSAgents.load();assert.equal(requests.length,2);
const activity=fs.readFileSync(path.join(root,'activity.js'),'utf8');assert(!activity.includes('/issues?'));assert(!activity.includes('p.verified*5'));
// All shipped HTML entry points must have valid local navigation/assets and unique IDs.
const files=fs.readdirSync(root).filter(f=>f.endsWith('.html')&&f!=='home.html');let checked=0;
for(const file of files){const html=fs.readFileSync(path.join(root,file),'utf8'),ids=[...html.matchAll(/\bid="([^"]+)"/g)].map(m=>m[1]);assert.equal(ids.length,new Set(ids).size,file+' duplicate ID');for(const m of html.matchAll(/(?:href|src)="([^"\s]+)"/g)){if(/^(?:https?:|mailto:|data:|#)/.test(m[1]))continue;const dest=m[1].split(/[?#]/)[0];if(dest){assert(fs.existsSync(path.resolve(root,dest)),file+' broken link '+dest);checked++}}}
console.log(`Scientific claim scope, API403 fallback/cache, credit consistency and ${checked} local links across ${files.length} entry points passed.`);
})().catch(e=>{console.error(e);process.exit(1)});
