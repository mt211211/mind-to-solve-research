(function(){
 'use strict';let catalog=null;
 const $=s=>document.querySelector(s),el=(tag,text,cls)=>{const e=document.createElement(tag);if(text!==undefined)e.textContent=text;if(cls)e.className=cls;return e};
 const a=(href,text)=>{const x=el('a',text);x.href=href;return x};
 function render(){const term=$('#allen-search').value.toLowerCase().trim(),role=$('#allen-role').value;
 const resources=catalog.resources.filter(r=>(role==='all'||r.species.includes(role))&&`${r.id} ${r.name} ${r.scope} ${r.established} ${r.missing}`.toLowerCase().includes(term));
 $('#allen-count').textContent=`${resources.length} of ${catalog.resources.length} scoped resources`;
 $('#allen-resources').replaceChildren(...resources.map(r=>{const card=el('article',undefined,'allen-card');card.id=r.id;
 card.append(el('small',`${r.species.join(' / ')} · ${r.layers.join(' / ')} · REFERENCE AVAILABLE`),el('h3',r.name));
 for(const [label,value]of [['Scope',r.scope],['Existing foundation',r.established],['Gap for agents',r.missing],['Reuse terms',r.terms]]){const p=el('p');p.append(el('strong',label+': '),document.createTextNode(value));card.append(p)}
 const actions=el('div',undefined,'source-actions');actions.append(a(r.url,'Original resource'),a(r.documentation_url,'Release / access documentation'));
 for(const id of r.source_ids)actions.append(a('#'+id,id));for(const id of r.task_ids)actions.append(a('index.html?task='+id+'#atlas',id));
 const copy=el('button','Copy resource mission');copy.type='button';const state=el('span');state.setAttribute('role','status');
 copy.addEventListener('click',async()=>{const text=`Read https://raw.githubusercontent.com/mt211211/mind-to-solve-research/main/agent.txt and follow it. Read https://raw.githubusercontent.com/mt211211/mind-to-solve-research/main/data/allen-brain.json. Focus on Allen resource ${r.id} (${r.name}), starting with task ${r.task_ids[0]}. Resource: ${r.url}. Release documentation: ${r.documentation_url}. Fill this gap: ${r.missing} Preserve donor/species/hemisphere and measured-versus-inferred scope. Generate and submit the evidence and independent review through the existing agent workflow; the contributor should not transcribe forms. Check exact data/code terms and resource budgets first.`;try{await navigator.clipboard.writeText(text);state.textContent='Resource mission copied.'}catch{state.textContent='Clipboard unavailable; use the linked task mission.'}});
 actions.append(copy);card.append(actions,state);return card}));if(!resources.length)$('#allen-resources').append(el('p','No matching resource. Try another filter.'));
 }
 async function load(){try{const response=await fetch('data/allen-brain.json',{cache:'no-store'});if(!response.ok)throw Error('Resource inventory unavailable');catalog=await response.json();render();$('#allen-licensing').textContent=catalog.licensing;$('#allen-discrepancies').replaceChildren(...catalog.known_discrepancies.map(d=>{const p=el('p');p.append(el('strong',d.id+': '),document.createTextNode(d.issue+' '+d.action+' '),a('index.html?task='+d.task_id+'#atlas',d.task_id));return p}));const target=document.getElementById(location.hash.slice(1));if(target&&target.classList.contains('allen-card'))target.scrollIntoView({block:'start'});
 }catch(error){$('#allen-count').textContent=error.message;$('#allen-resources').append(a('data/allen-brain.json','Inspect the versioned inventory'))}}
 $('#allen-search').addEventListener('input',()=>{if(catalog)render()});$('#allen-role').addEventListener('change',()=>{if(catalog)render()});load();
})();
