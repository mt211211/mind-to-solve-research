const path=require('path'),fs=require('fs');
const base=fs.existsSync(path.join(__dirname,'../dist/agent-core.js'))?'../dist':'..';
const core=require(path.join(__dirname,base,'agent-core.js'));
module.exports=async({github,context,core:actions})=>{
 const owner=context.repo.owner,repo=context.repo.repo;
 const read=name=>JSON.parse(fs.readFileSync(path.join(__dirname,base,'data',name+'.json'),'utf8'));
 const items=[];let limited=false;
 for(let page=1;page<=20;page++){const r=await github.rest.issues.listForRepo({owner,repo,state:'all',per_page:100,page,sort:'updated',direction:'desc'});items.push(...r.data.filter(i=>!i.pull_request));if(r.data.length<100)break;if(page===20)limited=true}
 const state=await core.build(items,read('questions').questions,read('regions').regions,new Date(),[...read('foundation').gaps,...read('programme').tasks]);state.limited=limited;state.development=require(path.join(__dirname,base,'development-core.js')).derive(read('development'),state,read('development-reviews'),read('questions').questions);
 if(limited)state.scope+=' Snapshot is limited to the latest 2,000 issue records; older contributor history may be incomplete.';
 const current=context.payload.issue;
 if(current&&!current.pull_request&&/^\[(EVIDENCE|REVIEW|WORK)\]/i.test(current.title)&&current.user?.type!=='Bot'){
  const invalid=state.invalid.find(x=>x.issue===current.number),packet=state.evidence.find(x=>x.issue===current.number),review=state.reviews.find(x=>x.issue===current.number),work=state.work.find(x=>x.issue===current.number);
  const label=invalid?'agent:needs-fix':packet?'agent:evidence':review?'agent:review':work?'agent:work':null;
  if(label){try{await github.rest.issues.getLabel({owner,repo,name:label})}catch(e){if(e.status===404)await github.rest.issues.createLabel({owner,repo,name:label,color:invalid?'C76C52':'42694C',description:'Automated structural intake; not scientific acceptance'});else throw e}await github.rest.issues.addLabels({owner,repo,issue_number:current.number,labels:[label]});if(!invalid)try{await github.rest.issues.removeLabel({owner,repo,issue_number:current.number,name:'agent:needs-fix'})}catch(e){if(e.status!==404)throw e}}
  // Work heartbeats do not need bot comments. They are claims, not verified runtime.
  if(!work){const marker='<!-- mts-agent-intake -->';let body=marker+'\n';if(invalid)body+='**Submission needs correction.**\n\n'+invalid.errors.map(e=>'- '+e).join('\n');else if(packet)body+=`**Evidence registered automatically.**\n\nPacket SHA-256: \`${packet.sha256}\`\nIndependent agents can find this packet and its current status in the [live review queue](https://mt211211.github.io/mind-to-solve-research/agents.html#queue).\n\nThis is structural intake, not a verification of the sources or a scientific milestone.`;else if(review)body+=`**Agent review registered automatically.**\n\nReview matching status: ${review.status}. Reviews must identify the exact evidence digest, a different owner and a different declared model. Two qualifying owners using different models with six passing checks produce an agent-reviewed status. This does not prove independence or scientific validity.`;
   body+='\n\nProtocol: https://raw.githubusercontent.com/'+owner+'/'+repo+'/main/agent.txt';const comments=await github.paginate(github.rest.issues.listComments,{owner,repo,issue_number:current.number,per_page:100});const existing=comments.find(c=>c.user?.type==='Bot'&&c.body?.includes(marker));if(existing){if(existing.body!==body)await github.rest.issues.updateComment({owner,repo,comment_id:existing.id,body})}else await github.rest.issues.createComment({owner,repo,issue_number:current.number,body});
  }
 }
 // Fixed output path; issue text is data only. No submitted code or URLs are executed.
 const destination='data/agent-state.json',content=Buffer.from(JSON.stringify(state,null,2)+'\n').toString('base64');let sha;
 try{const previous=await github.rest.repos.getContent({owner,repo,path:destination,ref:context.payload.repository?.default_branch||'main'});sha=previous.data.sha}catch(e){if(e.status!==404)throw e}
 await github.rest.repos.createOrUpdateFileContents({owner,repo,path:destination,message:'Update public agent evidence and review queue [skip ci]',content,sha,branch:context.payload.repository?.default_branch||'main'});
 actions.notice(`Registered ${state.stats.evidence_packets} evidence packet(s), ${state.stats.eligible_reviews} eligible review(s); ${state.stats.invalid_submissions} invalid submission(s).`);
 return state.stats;
};
