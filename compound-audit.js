(function(){
  'use strict';
  const $=s=>document.querySelector(s),el=(tag,text)=>{const n=document.createElement(tag);if(text!==undefined)n.textContent=text;return n};
  const link=(url,text)=>{const a=el('a',text);a.href=url;if(url.startsWith('https:')){a.target='_blank';a.rel='noopener noreferrer'}return a};
  let data,page=0;const size=10;
  function openStage(){const box=$('#article-audit');if(box?.tagName==='DETAILS'&&(location.hash==='#article-audit'||location.hash.startsWith('#audit-')))box.open=true;}
  openStage();window.addEventListener('hashchange',openStage);
  async function copy(entry){const text=MTSCompoundAudit.mission(data,entry);$('#audit-mission-text').textContent=text;$('#audit-mission-panel').hidden=false;try{await navigator.clipboard.writeText(text);$('#audit-copy-status').textContent='Mission copied. Paste it into your agent.'}catch{$('#audit-copy-status').textContent='Select the mission text below to copy it.'}}
  function card(entry){
    const box=el('article');box.className='audit-entry';box.id='audit-'+entry.slug;
    box.append(el('h3',entry.name),el('strong',entry.status==='in_progress'?'INITIAL REVIEW · VERIFICATION INCOMPLETE':entry.status==='complete'?'AUDIT COMPLETE · NOT A VERIFIED INTERVENTION':'AUDIT NOT STARTED'));
    const review=data.reviews[entry.slug];
    if(review){box.append(el('p',`${review.references.length} captured reference links · ${(review.claims||[]).length} initial claim records · full claim inventory incomplete`));
      const details=el('details');details.append(el('summary','Findings, original sources and remaining checks'));
      for(const f of review.findings||[])details.append(el('h4',f.location||f.issue),el('p',f.finding||f.note));
      for(const extra of review.additional_primary_checks||[]){const p=el('p');p.append(link(extra.url,'Additional primary record'),el('span',' — '+extra.check));details.append(p)}
      for(const c of review.claims||[]){const claim=el('div');claim.className='audit-claim';claim.append(el('strong',c.id+' · '+c.verdict.replaceAll('_',' ')),el('p',c.paraphrase),el('p',c.limitation));for(const u of c.cited_urls||[])claim.append(link(u,'Cited primary publication'));details.append(claim)}
      const refs=el('details');refs.append(el('summary','All captured reference links'));
      for(const ref of review.references){const p=el('p'),check=data.papers.find(s=>s.url===ref.url);p.append(link(ref.url,ref.title||ref.url));p.append(el('small',' · '+(check?.access||ref.access||'primary check pending').replaceAll('_',' ')));if(check){p.append(el('span',' — '+check.finding));for(const u of check.primary_urls||[])if(u!==ref.url)p.append(el('br'),link(u,'Inspected primary source'));}refs.append(p)}details.append(refs);
      const gaps=el('ul');for(const gap of [...(review.access_gaps||[]),...(review.unresolved||[])])gaps.append(el('li',gap));details.append(el('h4','Open checks'),gaps,el('p',review.coverage_note||'Full reference and claim verification remain open.'));box.append(details);
    }else box.append(el('p','Inventory entry only. No article or source audit has been completed here.'));
    const actions=el('div');actions.className='catalog-actions';const button=el('button',review?'Copy continuation mission':'Copy article audit mission');button.type='button';button.addEventListener('click',()=>copy(entry));actions.append(button,link(entry.url,'Source article'),link('agents.html?task='+data.task_id+'&target='+data.target_id+'#queue','Live evidence and reviews'));box.append(actions);return box;
  }
  function render(){
    const term=$('#audit-search').value.toLowerCase().trim(),filter=$('#audit-filter').value;
    const rows=data.entries.filter(e=>(filter==='all'||e.status===filter)&&`${e.name} ${e.slug}`.toLowerCase().includes(term));const pages=Math.max(1,Math.ceil(rows.length/size));page=Math.min(page,pages-1);
    $('#audit-result-count').textContent=`${rows.length.toLocaleString()} matching entries · page ${page+1} of ${pages}`;
    $('#audit-entries').replaceChildren(...rows.slice(page*size,(page+1)*size).map(card));if(!rows.length)$('#audit-entries').append(el('p','No matching entries.'));
    $('#audit-prev').disabled=page===0;$('#audit-next-page').disabled=page>=pages-1;
  }
  async function load(){try{const r=await fetch('data/compound-audit.json');if(!r.ok)throw Error('Audit checkpoint unavailable');data=await r.json();$('#audit-checkpoint').textContent=`${data.counts.inventory_entries.toLocaleString()} entries · ${data.counts.in_progress} initial reviews · ${data.counts.completed} exhaustive audits complete. Curated checkpoint: ${data.updated_at}.`;
    $('#audit-resume').disabled=false;$('#audit-resume').addEventListener('click',async()=>{let state={};try{if(window.MTSAgents)state=(await MTSAgents.load(true)).state}catch{}const entry=MTSCompoundAudit.select(data,state);if(entry)copy(entry)});
    const requested=location.hash.startsWith('#audit-')?decodeURIComponent(location.hash.slice(7)):'';if(data.entries.some(e=>e.slug===requested))$('#audit-search').value=requested;render();
  }catch(e){$('#audit-checkpoint').textContent=e.message+'. The versioned research records remain available in the repository.'}}
  for(const id of ['audit-search','audit-filter'])$('#'+id).addEventListener(id==='audit-search'?'input':'change',()=>{page=0;if(data)render()});
  $('#audit-prev').addEventListener('click',()=>{page--;render()});$('#audit-next-page').addEventListener('click',()=>{page++;render()});load();
})();
