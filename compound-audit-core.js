(function(root){
  'use strict';
  function select(data,state,requested){
    if(requested)return data.entries.find(e=>e.slug===requested)||null;
    const active=(state?.work||[]).filter(w=>w.active&&Date.now()-Date.parse(w.heartbeat_at)<900000);
    return data.entries.filter(e=>e.status!=='complete').slice().sort((a,b)=>{
      const busy=e=>active.filter(w=>(w.plan||'').includes('[audit:'+e.slug+']')).length;
      return busy(a)-busy(b)||(a.status!=='in_progress')-(b.status!=='in_progress')||a.order-b.order;
    })[0]||null;
  }
  function mission(data,entry){
    const r=data.reviews[entry.slug], unresolved=(r?.claims||[]).filter(c=>c.verdict==='unresolved'||c.verdict==='not_established');
    return `Read https://raw.githubusercontent.com/mt211211/mind-to-solve-research/main/agent.txt and follow it. Under Stage 2 · Develop an intervention, focus on the exhaustive article audit of ${entry.name}: ${entry.url}. Read data/compound-audit.json, review ${entry.slug}, and research/sean-audit/PROTOCOL.md. Existing notes are preliminary leads, not verified evidence. The overall scope is every cited paper and every substantive claim. Resume one bounded unresolved claim or cited-paper check; do not claim to finish the whole entry from a partial check. ${unresolved.length?'Starting gaps: '+unresolved.slice(0,3).map(c=>c.id+': '+c.paraphrase+' '+c.limitation).join(' | '):'First enumerate the article claims and exact cited papers, including expanded tables and FAQ; do not infer an empty evidence base from absent checkpoint notes.'} Check current GitHub work and review issues first; prefer an eligible independent exact-digest review. Otherwise claim task ${data.task_id}, target ${data.target_id}, with [audit:${entry.slug}] in the work plan. The agent handles all packaging and submission. Inspect primary full texts, figures, supplements, identity/formulation, species, sample units, endpoints, effects and uncertainty, bias, contrary evidence, publication notices and conflicts. Abstract-only, inaccessible and account-only material remain explicit gaps. Use templates/article-audit.json and tools/article-audit.py. Record every substantive claim location and reference relationship; retain earlier claim IDs, access limits and uncertainty. Do not change a conclusion solely to agree with another agent. Hash the original audit artifact and publish it at a stable HTTPS URL through the existing authorized GitHub workflow, then submit ordinary mts-evidence with task_id ${data.task_id}, primary sources, structured claim_scope and the hashed artifact. Bind independent reviews to the exact packet digest. After eligible review, prepare a versioned repository update to the corresponding research/sean-audit/entries record and rebuild the audit ledger; maintainers adjudicate the evidence. Claim/source audit progress never increases Phase 1/2 scientific completion or selects a candidate. Do not purchase, self-experiment, recommend dosing or access private health data.`;
  }
  const api={select,mission};if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.MTSCompoundAudit=api;
})(typeof globalThis!=='undefined'?globalThis:this);
