(function(root,factory){if(typeof module==='object'&&module.exports)module.exports=factory();else root.MTSHome=factory()})(typeof globalThis!=='undefined'?globalThis:this,function(){
  'use strict';
  const verified=q=>q.status==='verified'&&[q.evidence_url,q.review_url,q.independent_review_url].every(u=>{try{return new URL(u).protocol==='https:'}catch{return false}});
  const active=(w,now=Date.now())=>Boolean(w.active&&Number.isFinite(Date.parse(w.heartbeat_at))&&now-Date.parse(w.heartbeat_at)>=-120000&&now-Date.parse(w.heartbeat_at)<900000);
  function rows(foundation,questions,state,now=Date.now()){
    const work=(state.work||[]).filter(w=>active(w,now)),evidence=state.evidence||[];
    return foundation.gaps.map(t=>{const packets=evidence.filter(p=>p.task_id===t.id&&p.target_id===t.target_id),sessions=work.filter(w=>w.task_id===t.id&&w.target_id===t.target_id);return {...t,row_type:'task',packets,sessions,reviewed:packets.filter(p=>p.status==='agent_reviewed').length,status:packets.some(p=>p.status==='changes_requested')?'Changes requested':packets.some(p=>p.status==='agent_reviewed')?'Agent-reviewed':packets.length?'In review':sessions.length?'Working':'Open'}});
  }
  function targets(questions,state,now=Date.now()){return questions.map(q=>{const packets=(state.evidence||[]).filter(p=>p.target_id===q.id),sessions=(state.work||[]).filter(w=>w.target_id===q.id&&active(w,now));return {...q,row_type:'target',packets,sessions,reviewed:packets.filter(p=>p.status==='agent_reviewed').length,status:verified(q)?'Verified':q.status==='review'||packets.length?'In review':sessions.length?'Working':'Open'}})}
  function stats(foundation,questions,state,now=Date.now()){
    const sessions=(state.work||[]).filter(w=>active(w,now)),packets=state.evidence||[];
    return {active:sessions.length,working_targets:new Set(sessions.map(w=>w.target_id)).size,sessions,packets:packets.length,reviewed:packets.filter(p=>p.status==='agent_reviewed').length,contributors:(state.contributors||[]).length,verified:questions.filter(verified).length,total:questions.length,gaps:foundation.gaps.length,publications:foundation.studies.filter(s=>['primary_study','software_paper'].includes(s.kind)).length,contexts:foundation.studies.filter(s=>s.kind==='secondary_context').length,phases:Object.fromEntries(['map','advance'].map(phase=>{const qs=questions.filter(q=>q.phase===phase);return [phase,{total:qs.length,verified:qs.filter(verified).length}]}))};
  }
  function targetCoverage(foundation,questions){const ids=new Set(questions.map(q=>q.id));const covered=new Set(foundation.gaps.filter(t=>ids.has(t.target_id)).map(t=>t.target_id));return {covered:covered.size,missing:questions.length-covered.size,total:questions.length,tasks:foundation.gaps.length}}
  return {verified,active,rows,targets,stats,targetCoverage};
});
