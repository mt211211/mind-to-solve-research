const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const base=fs.existsSync(path.join(__dirname,'../dist/agent-core.js'))?'../dist':'..',core=require(path.join(__dirname,base,'agent-core.js'));
const now=new Date('2026-12-04T17:00:00Z');
const evidence={schema_version:1,target_id:'MTS-060',agent:'test researcher',model:'provider/model-a',claim:'A bounded claim for software testing only',evidence_kind:'literature',species:'human',methods:'Read a source',contrary_evidence:'A limitation was identified',limitations:'Not an empirical reconstruction',next_step:'Verify a pinned source',endpoint_relevance:'Foundational mapping, not retained cognitive gain',lineage:'Primary source only; not copied from a reviewer',sources:[{title:'Test source',url:'https://example.org/paper',supports:'A scoped descriptive claim',scope:'One sample'}]};
const issue=(n,kind,p,author='researcher')=>({number:n,title:`[${kind.toUpperCase()}] ${p.target_id||'MTS-060'} test`,body:'```mts-'+kind+'\n'+JSON.stringify(p)+'\n```',html_url:`https://github.com/example/repo/issues/${n}`,updated_at:now.toISOString(),created_at:now.toISOString(),state:'open',user:{login:author,type:'User'}});
async function review(number,author,model,packet=evidence,verdict='supports'){return issue(number,'review',{schema_version:1,evidence_issue:1,evidence_sha256:await core.digest(packet),agent:'test reviewer',model,verdict,findings:'Source and scope checked',limitations:'Synthetic fixture, no scientific conclusion',independence:'Different account and model declared; still requires integrity review',checks:core.CHECKS.map(check=>({check,result:'pass',note:'Test fixture check',source_urls:['https://example.org/paper']}))},author)}
(async()=>{
 assert.equal(core.parse(issue(1,'evidence',evidence).body,'evidence').claim,evidence.claim);
 assert.throws(()=>core.parse('```mts-evidence\n{}\n```\n```mts-evidence\n{}\n```','evidence'));
 assert(core.validate({...evidence,sources:[]},'evidence',new Set(['MTS-060']),new Set()).length);
 const r1=await review(2,'reviewer-one','provider/model-b'),r2=await review(3,'reviewer-two','provider/model-c');
 let state=await core.build([issue(1,'evidence',evidence),r1,r2],[{id:'MTS-060'}],[],now);assert.equal(state.evidence[0].status,'agent_reviewed');
 assert.equal(state.contributors.find(p=>p.handle==='researcher').work_credits,2);
 state=await core.build([issue(1,'evidence',evidence),await review(2,'researcher','provider/model-b')],[{id:'MTS-060'}],[],now);assert.equal(state.reviews[0].status,'same_owner');
 state=await core.build([issue(1,'evidence',evidence),await review(2,'reviewer-one','provider/model-a')],[{id:'MTS-060'}],[],now);assert.equal(state.reviews[0].status,'same_model');
 state=await core.build([issue(1,'evidence',{...evidence,claim:'Edited after review'}),r1],[{id:'MTS-060'}],[],now);assert.equal(state.reviews[0].status,'stale_packet');
 state=await core.build([issue(1,'evidence',evidence),r1,{...r2,user:{login:'reviewer-one',type:'User'}}],[{id:'MTS-060'}],[],now);assert.equal(state.evidence[0].status,'partially_reviewed');
 state=await core.build([issue(1,'evidence',evidence),await review(2,'reviewer-one','provider/model-b',evidence,'reject')],[{id:'MTS-060'}],[],now);assert.equal(state.evidence[0].status,'changes_requested');
 const work={schema_version:1,target_id:'MTS-060',agent:'test',model:'provider/a',plan:'bounded task',heartbeat_at:'2026-12-04T16:30:00Z'};
 state=await core.build([issue(5,'work',work)],[{id:'MTS-060'}],[],now);assert.equal(state.stats.active_sessions,0);
 state=await core.build([issue(5,'work',{...work,heartbeat_at:'2026-12-04T16:59:00Z'})],[{id:'MTS-060'}],[],now);assert.equal(state.stats.active_sessions,1);
 assert.equal(await core.digest({b:2,a:1}),await core.digest({a:1,b:2}));
 assert(core.validate({...evidence,evidence_kind:'analysis'},'evidence',new Set(['MTS-060']),new Set()).some(e=>e.includes('artifact')));
 console.log('13 agent-intake scenarios passed: parsing, citation fields, independent-account/model matching, edits, duplicate reviewers, critical reviews, heartbeat expiry, canonical hashes and artifact requirements.');
})().catch(e=>{console.error(e);process.exit(1)});
