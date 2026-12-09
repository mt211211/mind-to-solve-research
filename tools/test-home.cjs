const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const root=fs.existsSync(path.join(__dirname,'../dist/home-model.js'))?path.join(__dirname,'../dist'):path.join(__dirname,'..');
const model=require(path.join(root,'home-model.js'));
const read=n=>JSON.parse(fs.readFileSync(path.join(root,'data',n+'.json'),'utf8'));
const f=read('foundation'),q=read('questions').questions,r=read('regions').regions;
const empty={work:[],evidence:[],reviews:[],contributors:[]},now=Date.parse('2026-12-07T12:00:00Z');
const stats=model.stats(f,q,empty,now);
assert.deepEqual(model.targetCoverage(f,q),{covered:36,missing:28,total:64,tasks:71});
assert.equal(model.stats({...f,studies:[{kind:'resource_catalog'}]},q,empty,now).publications,0);
assert.equal(stats.verified,0);assert.equal(stats.active,0);assert.equal(stats.reviewed,0);assert.equal(stats.total,64);assert.equal(stats.gaps,71);assert.equal(stats.publications,56);assert.equal(stats.contexts,1);
// Source availability must never turn into project evidence, leaderboard credits or scientific completion.
assert(model.rows(f,q,empty,now).every(t=>t.status==='Open'&&!t.packets.length));
const first=f.gaps[0],second=f.gaps[1],state={...empty,work:[{active:true,task_id:first.id,target_id:first.target_id,heartbeat_at:'2026-12-07T11:59:00Z'},{active:true,task_id:second.id,target_id:second.target_id,heartbeat_at:'2026-12-07T11:40:00Z'},{active:true,heartbeat_at:'2026-12-07T12:05:00Z',target_id:first.target_id}],evidence:[{task_id:second.id,target_id:second.target_id,status:'agent_reviewed'}]};
const rows=model.rows(f,q,state,now);assert.equal(rows[0].status,'Working');assert.equal(rows[1].status,'Agent-reviewed');assert.equal(rows[1].sessions.length,0);assert.equal(model.stats(f,q,state,now).active,1);assert.equal(model.stats(f,q,state,now).verified,0);
assert(!model.verified({...q[0],status:'verified'}));assert(!model.verified({...q[0],status:'verified',evidence_url:'https://example.org',review_url:'javascript:alert(1)',independent_review_url:'https://example.org/review'}));
assert.equal(model.rows(f,q,{...empty,evidence:[{task_id:first.id,target_id:second.target_id,status:'agent_reviewed'}]},now)[0].status,'Open');
const ids=new Set(f.studies.map(s=>s.id)),tasks=new Set(f.gaps.map(t=>t.id));
assert.equal(f.coverage.length,10);for(const c of f.coverage){assert(c.known&&c.missing);assert(c.source_ids.every(id=>ids.has(id)));assert(c.task_ids.every(id=>tasks.has(id)))}
for(const region of r)for(const id of region.foundation_candidate_ids||[]){const source=f.studies.find(s=>s.id===id);assert.equal(source.species,'Human');assert.equal(source.kind,'primary_study');assert(!source.hemispheres.length);assert(!region.foundation_ids.includes(id));assert(source.region_slugs.includes(region.slug))}
for(const gap of f.gaps){assert.equal(gap.phase,q.find(x=>x.id===gap.target_id).phase)}
// Browser entry points have the referenced local assets and uniquely named JS-bound elements.
for(const page of ['index','foundation']){const html=fs.readFileSync(path.join(root,page+'.html'),'utf8');const ids=[...html.matchAll(/\bid="([^"]+)"/g)].map(m=>m[1]);assert.equal(ids.length,new Set(ids).size,page+' duplicate DOM ID');for(const m of html.matchAll(/(?:src|href)="([^"#?]+\.(?:js|css))"/g))assert(fs.existsSync(path.join(root,m[1])),m[1]);}
console.log('Homepage status accounting, stale/future sessions, source-credit separation, exact task matching, coverage links, hemisphere scope and entry assets passed.');
