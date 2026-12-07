const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const root=fs.existsSync(path.join(__dirname,'../dist/data/foundation.json'))?path.join(__dirname,'../dist'):path.join(__dirname,'..');
const read=name=>JSON.parse(fs.readFileSync(path.join(root,'data',name+'.json'),'utf8'));
const foundation=read('foundation'),questions=read('questions').questions,regions=read('regions').regions;
const sources=new Map(foundation.studies.map(s=>[s.id,s]));assert.equal(sources.size,foundation.studies.length);assert.equal(new Set(foundation.gaps.map(t=>t.id)).size,foundation.gaps.length);
for(const study of foundation.studies){assert(study.finding&&study.limit&&study.scope&&study.basis);assert.equal(new URL(study.url).protocol,'https:');assert.equal(new URL(study.data_url).protocol,'https:')}
for(const gap of foundation.gaps){assert(questions.some(q=>q.id===gap.target_id));assert(gap.source_ids.every(id=>sources.has(id)));assert(gap.acceptance&&gap.question)}
for(const r of regions)for(const id of r.foundation_ids||[]){const source=sources.get(id);assert(source);assert.equal(source.species,'Human');assert.equal(source.kind,'primary_study');assert(source.hemispheres.includes(r.hemisphere));assert(source.region_slugs.includes('all')||source.region_slugs.includes(r.slug))}
assert(regions.find(r=>r.id==='LH-TEMPORAL').foundation_ids.includes('REF-006'));
assert(!regions.find(r=>r.id==='RH-TEMPORAL').foundation_ids.includes('REF-006'));
assert.equal(sources.get('REF-015').kind,'secondary_context');
assert(foundation.studies.filter(s=>s.project==='brainchop').every(s=>s.kind==='software_paper'&&!s.hemispheres.length));
const core=require(path.join(root,'agent-core.js')),tasks=new Map(foundation.gaps.map(t=>[t.id,t]));
const work={schema_version:1,target_id:'MTS-060',agent:'Fixture',model:'provider/model',plan:'A bounded fixture',heartbeat_at:new Date().toISOString(),task_id:'FND-003'};
assert.deepEqual(core.validate(work,'work',new Set(questions.map(q=>q.id)),new Set(regions.map(r=>r.id)),tasks),[]);
assert(core.validate({...work,target_id:'MTS-019'},'work',new Set(questions.map(q=>q.id)),new Set(),tasks).includes('unknown task_id or target mismatch'));
assert(core.validate({...work,task_id:'FND-999'},'work',new Set(questions.map(q=>q.id)),new Set(),tasks).includes('unknown task_id or target mismatch'));
console.log(`${foundation.studies.length} source scopes, ${foundation.gaps.length} target-linked gaps, hemisphere associations, tool/context separation and task mismatch checks passed.`);
(async()=>{const packet={schema_version:1,target_id:'MTS-060',task_id:'FND-003',agent:'Fixture',model:'fixture/model',claim:'Fixture only; no live submission',evidence_kind:'literature',species:'human',methods:'Source check',contrary_evidence:'Scope limits',limitations:'Test fixture',next_step:'Check a bounded count',endpoint_relevance:'Foundational only',lineage:'Fixture lineage',sources:[{title:'Fixture',url:'https://example.org/paper',supports:'Fixture claim',scope:'One sample'}]};const issue={number:900,title:'[EVIDENCE] MTS-060 fixture',body:'```mts-evidence\n'+JSON.stringify(packet)+'\n```',html_url:'https://github.com/example/repo/issues/900',state:'open',updated_at:new Date().toISOString(),user:{login:'fixture',type:'User'}};const state=await core.build([issue],questions,regions,new Date(),foundation.gaps);assert.equal(state.evidence[0].task_id,'FND-003');assert.equal(state.review_queue[0].task_id,'FND-003');assert.equal(state.evidence[0].status,'awaiting_review');console.log('Foundation task IDs survive automatic intake and review-queue export without promoting scientific status.');})().catch(e=>{console.error(e);process.exit(1)});
