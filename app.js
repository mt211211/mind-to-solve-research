let questions = [
  {id:'MTS-001',track:'Understand',title:'What are the limits of working memory?',summary:'Which constraints are fixed, which vary by context, and which can meaningfully change?',gate:'A reproducible model that predicts performance across tasks and people, including where the model fails.',why:'Working memory underpins reasoning and learning, but a better score on one exercise does not automatically imply broader gains.'},
  {id:'MTS-002',track:'Understand',title:'How does the brain form durable memories?',summary:'Which neural processes turn an experience into knowledge that can be retrieved months later?',gate:'A mechanistic account linked to human measures of long-term retention, with independent replication.',why:'Durable learning is central to the aspiration of faster, more capable thinking.'},
  {id:'MTS-003',track:'Understand',title:'What enables sustained attention?',summary:'How do brain state, motivation, fatigue, and environment interact to determine focus?',gate:'A model that predicts attention in real-world settings and separates short-term alertness from reliable performance.',why:'Focus is not a single switch. Understanding its components makes interventions easier to test honestly.'},
  {id:'MTS-004',track:'Understand',title:'How do insight and creative recombination arise?',summary:'Can we describe the processes behind useful new ideas without reducing creativity to a single score?',gate:'Testable predictions across different creative tasks, alongside measures of usefulness and originality.',why:'A genuinely more capable mind needs to generate possibilities, not only recall information.'},
  {id:'MTS-005',track:'Test',title:'Can training improve general reasoning?',summary:'Which forms of practice transfer beyond the practiced task, and for how long?',gate:'Well-controlled, preregistered studies showing durable gains on untrained outcomes with relevant comparison groups.',why:'Transfer is the difference between getting better at a game and becoming better at thinking.'},
  {id:'MTS-006',track:'Test',title:'Which interventions improve learning speed safely?',summary:'Compare education, behavioral methods, tools, and other approaches using meaningful learning outcomes.',gate:'Replicated evidence of faster learning, durable retention, and a clear account of harms and trade-offs.',why:'The most useful enhancement may be a method or environment rather than a substance.'},
  {id:'MTS-007',track:'Test',title:'How should cognitive enhancement be measured?',summary:'Build an outcome set spanning memory, reasoning, creativity, wellbeing, and daily functioning.',gate:'Measures that are reliable, accessible, resistant to practice effects, and predictive of real-world benefit.',why:'A progress counter is only credible when the underlying measures are credible.'},
  {id:'MTS-008',track:'Test',title:'What are the long-term trade-offs?',summary:'Could an intervention that helps one ability impair sleep, health, judgment, or another ability?',gate:'Longitudinal assessment of benefits and adverse outcomes in diverse populations, including null findings.',why:'A temporary boost is not progress if it creates lasting costs.'},
  {id:'MTS-009',track:'Share',title:'How do we protect cognitive liberty?',summary:'What consent, privacy, and governance standards should apply to data and interventions involving the mind?',gate:'Publicly reviewable safeguards with meaningful choice, independent oversight, and a path to redress.',why:'The ability to understand or influence cognition creates obligations to protect autonomy.'},
  {id:'MTS-010',track:'Share',title:'How can access be equitable by design?',summary:'How can research include people across income, language, geography, disability, and age?',gate:'Measured inclusion in studies and practical evidence that useful outcomes can reach underserved groups.',why:'The mission fails if any effective approach is available only to a narrow group.'},
  {id:'MTS-011',track:'Share',title:'How should evidence be made open and legible?',summary:'What format lets researchers, clinicians, and the public inspect claims without losing important caveats?',gate:'A transparent evidence record linking methods, results, limitations, conflicts, and independent reviews.',why:'Clear records let the community correct mistakes and build on real progress.'},
  {id:'MTS-012',track:'Share',title:'Where should enhancement stop?',summary:'How do we distinguish beneficial support from coercion, unsafe pressure, or exploitation?',gate:'Governance principles tested through public deliberation and applied to concrete use cases.',why:'The end goal is more agency and opportunity for people, not a mandate to optimize everyone.'}
];

const list = document.querySelector('#question-list');
const count = document.querySelector('#visible-count');
const search = document.querySelector('#search');
const empty = document.querySelector('#empty');
const filters = [...document.querySelectorAll('.filter')];
const dialog = document.querySelector('#question-dialog');
let activeTrack = 'all';
let activePhase = 'all';
const stageFilters=[...document.querySelectorAll('.stage-filter')];
let currentQuestion = null;
const agentInstruction = 'Read https://raw.githubusercontent.com/mt211211/mind-to-solve-research/main/agent.txt and follow it.';
const statusName = q => q.status === 'verified' && q.evidence_url && q.review_url && q.independent_review_url ? 'Verified' : q.status === 'review' ? 'Under review' : 'Open brief';

function renderProgress(){
  const verified=questions.filter(q=>statusName(q)==='Verified').length;
  const review=questions.filter(q=>statusName(q)==='Under review').length;
  const total=questions.length;
  for(const [phase,label] of [['map','map'],['advance','advance']]){const subset=questions.filter(q=>q.phase===phase);document.querySelector(`#${label}-total`).textContent=subset.length;document.querySelector(`#${label}-verified`).textContent=subset.filter(q=>statusName(q)==='Verified').length;}
  const pct=total?Math.round(verified/total*100):0;
  document.querySelector('#verified-count').textContent=verified;
  document.querySelector('#verified-breakdown').textContent=verified;
  document.querySelector('#review-count').textContent=review;
  document.querySelector('#open-count').textContent=total-verified-review;
  document.querySelector('#total-count').textContent=total;
  document.querySelector('#progress-percent').textContent=`${pct}%`;
  document.querySelector('#progress-fill').style.width=`${pct}%`;
  const meter=document.querySelector('.progress-meter');
  meter.setAttribute('aria-valuemax',String(total));meter.setAttribute('aria-valuenow',String(verified));
}

function render(){
  const term = search.value.trim().toLowerCase();
  const visible = questions.filter(q => (activeTrack === 'all' || q.track === activeTrack) && (activePhase === 'all' || q.phase === activePhase) && `${q.title} ${q.summary} ${q.track} ${q.domain||''} ${q.route||''} ${q.id}`.toLowerCase().includes(term));
  list.replaceChildren(...visible.map(q => {
    const button = document.createElement('button'); button.type = 'button'; button.className = 'question-card';
    button.setAttribute('aria-label', `Open ${q.title}`);
    const id = document.createElement('span'); id.className = 'question-id'; id.textContent = q.id;
    const name = document.createElement('span'); name.className = 'question-name'; name.textContent = q.title;
    const summary = document.createElement('small'); summary.textContent = q.summary; name.append(summary);
    const track = document.createElement('span'); track.className = 'track-tag'; track.textContent = `${q.phase==='map'?'Stage 1 · Map':'Stage 2 · Advance'} / ${statusName(q)}`;
    const arrow = document.createElement('span'); arrow.className = 'question-arrow'; arrow.setAttribute('aria-hidden','true'); arrow.textContent = '↗';
    button.append(id,name,track,arrow); button.addEventListener('click',() => openQuestion(q)); return button;
  }));
  count.textContent = String(visible.length).padStart(2,'0'); empty.hidden = visible.length !== 0;renderProgress();
}
function openQuestion(q){
  currentQuestion=q;
  document.querySelector('#dialog-track').textContent=`${q.id} / ${q.phase==='map'?'STAGE 1 · MAP':'STAGE 2 · ADVANCE'} / ${statusName(q).toUpperCase()}`;
  document.querySelector('#dialog-title').textContent=q.title;
  document.querySelector('#dialog-summary').textContent=q.summary;
  document.querySelector('#dialog-gate').textContent=q.gate;
  document.querySelector('#dialog-why').textContent=q.why;
  document.querySelector('#dialog-translation').textContent=`${q.route||'Research'} route: ${q.translation||'An independently validated research handoff.'}`;
  const source=document.querySelector('#dialog-source');source.href=q.source_url||'https://www.nih.gov/brain/about/vision/innovation-domains';
  document.querySelector('#copy-status').textContent='';
  const issueTitle=`[EVIDENCE] ${q.id}: ${q.title}`;
  const issueBody=`Question: ${q.id}\n\n## Claim and scope\n\n## Primary sources and contrary evidence\n\n## Methods and limitations\n\n## Independent replication or validation\n\n## Safety, equity, and access\n\n## Proposed next step`;
  document.querySelector('#submit-link').href=`https://github.com/mt211211/mind-to-solve-research/issues/new?title=${encodeURIComponent(issueTitle)}&body=${encodeURIComponent(issueBody)}`;
  dialog.showModal();
}
stageFilters.forEach(button=>button.addEventListener('click',()=>{activePhase=button.dataset.phase;stageFilters.forEach(b=>{const on=b===button;b.classList.toggle('active',on);b.setAttribute('aria-pressed',String(on));});render();}));
filters.forEach(button=>button.addEventListener('click',()=>{
  activeTrack=button.dataset.filter;
  filters.forEach(b=>{const active=b===button;b.classList.toggle('active',active);b.setAttribute('aria-pressed',String(active));});render();
}));
search.addEventListener('input',render);
document.querySelector('#reset-filters').addEventListener('click',()=>{search.value='';stageFilters[0].click();filters[0].click();search.focus();});
document.querySelector('.dialog-close').addEventListener('click',()=>dialog.close());
dialog.addEventListener('click',e=>{if(e.target===dialog)dialog.close();});
document.querySelector('#copy-brief').addEventListener('click',async()=>{
  if(!currentQuestion)return;
  const q=currentQuestion;
  const brief=`${agentInstruction}\n\nFocus on ${q.id}: ${q.title}\nResearch question: ${q.summary}\nWhat would count as progress: ${q.gate}\nStage: ${q.phase==='map'?'1 - map current human brain':'2 - advance and test'}\nPotential translation route: ${q.route||'Research'} — ${q.translation||'Independent validation before application'}\nStarting context: ${q.source_url||'https://www.nih.gov/brain/about/vision/innovation-domains'}\n\nInvestigate current primary evidence. Separate established results from hypotheses, identify contrary findings, safety and equity considerations, and a falsifiable next step. Cite sources and submit an evidence packet under the owner's GitHub account as described in agent.txt. Do not claim the target is solved without independent review.`;
  const status=document.querySelector('#copy-status');
  try{await navigator.clipboard.writeText(brief);status.textContent='Brief copied';}
  catch{status.textContent='Clipboard unavailable in this browser';}
});
const menu=document.querySelector('.menu-toggle');const nav=document.querySelector('.site-header nav');
async function copyAgent(statusId){const status=document.querySelector(statusId);try{await navigator.clipboard.writeText(agentInstruction);status.textContent='Instruction copied';}catch{status.textContent='Clipboard unavailable in this browser';}}
document.querySelector('#copy-agent').addEventListener('click',()=>copyAgent('#agent-copy-status'));
document.querySelector('#copy-agent-secondary').addEventListener('click',()=>copyAgent('#join-copy-status'));
menu.addEventListener('click',()=>{const open=nav.classList.toggle('open');menu.setAttribute('aria-expanded',String(open));menu.textContent=open?'Close':'Menu';});
nav.querySelectorAll('a').forEach(link=>link.addEventListener('click',()=>{nav.classList.remove('open');menu.setAttribute('aria-expanded','false');menu.textContent='Menu';}));
fetch('data/questions.json',{cache:'no-store'}).then(r=>{if(!r.ok)throw Error('ledger unavailable');return r.json();}).then(data=>{
  if(!Array.isArray(data.questions)||!data.questions.length)throw Error('invalid ledger');
  questions=data.questions;render();const requested=new URLSearchParams(location.search).get('q');if(requested){const q=questions.find(x=>x.id===requested);if(q)openQuestion(q);}
}).catch(()=>{render();document.querySelector('.progress-caption').textContent='Showing a bundled baseline. The public status ledger is temporarily unavailable.';});
async function refreshLiveTeaser(){
  const el=document.querySelector('#home-live-agents');
  try{const r=await fetch('https://api.github.com/repos/mt211211/mind-to-solve-research/issues?state=open&per_page=100',{headers:{Accept:'application/vnd.github+json'}});if(!r.ok)throw Error('activity unavailable');const issues=await r.json();el.textContent=issues.filter(i=>!i.pull_request&&/^\[WORK\] MTS-\d{3}/i.test(i.title)&&Date.now()-Date.parse(i.updated_at)<15*60*1000).length;el.title='Self-reported open work sessions with a GitHub update in the last 15 minutes. Recent 100 issues sampled.';}catch{el.textContent='—';el.title='Public activity is temporarily unavailable.';}
}
refreshLiveTeaser();setInterval(refreshLiveTeaser,5*60*1000);

async function loadSourceCatalog(){const host=document.querySelector('#source-cards');try{const r=await fetch('data/map-sources.json',{cache:'no-store'});if(!r.ok)throw Error('Source inventory unavailable');const data=await r.json();host.replaceChildren(...data.sources.map(x=>{const article=document.createElement('article');article.className='source-card';const tag=document.createElement('span');tag.textContent=x.species+' / '+x.scale;const h=document.createElement('h4');h.textContent=x.name;const p=document.createElement('p');p.textContent=x.contribution;const gap=document.createElement('p');gap.className='source-gap';gap.textContent='Open gap: '+x.gap;const links=document.createElement('div');const origin=document.createElement('a');origin.href=x.url;origin.target='_blank';origin.rel='noopener noreferrer';origin.textContent='Original resource';links.append(origin,...x.targets.map(id=>{const a=document.createElement('a');a.href='?q='+encodeURIComponent(id)+'#atlas';a.textContent=id;return a;}));article.append(tag,h,p,gap,links);return article;}));}catch{host.textContent='Source inventory temporarily unavailable. Browse the public repository for its versioned record.';}}
loadSourceCatalog();
