"""Offline compound evidence-audit completeness checker; no science promotion."""
import argparse,datetime,json,re
from pathlib import Path
from urllib.parse import urlsplit
ROOT=Path(__file__).resolve().parents[1];STATIC=ROOT/'dist' if (ROOT/'dist/data').exists() else ROOT
def text(x):return isinstance(x,str) and len(x.strip())>=3 and not x.startswith('REPLACE')
def url(x):
 try:
  u=urlsplit(x);return u.scheme=='https' and bool(u.hostname) and not u.username and not u.password
 except (TypeError,ValueError):return False
def validate(value,task_ids):
 errors=[]
 if not isinstance(value,dict):return ['Audit must be an object']
 if value.get('schema_version')!=1:errors.append('schema_version must be 1')
 if not text(value.get('audit_id')):errors.append('audit_id required')
 if value.get('task_id') not in task_ids:errors.append('Known compound-route task_id required')
 for field in ['claim','data_privacy']:
  if not text(value.get(field)):errors.append(field+' required')
 intervention=value.get('intervention',{})
 for field in ['name','identity','formulation','route','relationship_to_tested_intervention']:
  if not isinstance(intervention,dict) or not text(intervention.get(field)):errors.append('intervention.'+field+' required')
 search=value.get('search',{})
 if not isinstance(search,dict):errors.append('search object required');search={}
 try:datetime.date.fromisoformat(search.get('date',''))
 except (ValueError,TypeError):errors.append('ISO search.date required')
 for field in ['queries','sources_searched']:
  if not isinstance(search.get(field),list) or not search[field] or not all(text(x) for x in search[field]):errors.append('search.'+field+' nonempty text array required')
 if not text(search.get('coverage_limits')):errors.append('search.coverage_limits required')
 studies=value.get('studies')
 if not isinstance(studies,list) or not studies:errors.append('At least one source-screening record required');studies=[]
 seen=set()
 for i,s in enumerate(studies):
  if not isinstance(s,dict):errors.append(f'studies[{i}] must be object');continue
  prefix=f'studies[{i}].'
  for field in ['citation_id','intervention_identity','relationship','population_state','sample_units','design','comparator','outcome_hierarchy','effect_and_uncertainty','attrition_multiplicity','funding_conflicts','publication_status','source_access','retention','safety','limitations']:
   if not text(s.get(field)):errors.append(prefix+field+' required (explicit unknown with reason is allowed)')
  if not url(s.get('url')):errors.append(prefix+'safe original-source https URL required')
  if s.get('citation_id') in seen:errors.append(prefix+'duplicate citation_id; merge duplicate reports and document trial overlap')
  seen.add(s.get('citation_id'))
  if s.get('relationship') not in ['same_intervention','related_intervention','mechanism_only','background','unresolved']:errors.append(prefix+'relationship must distinguish exact versus related evidence')
  if s.get('source_access') not in ['full_text','abstract_only','metadata_only','unavailable']:errors.append(prefix+'source_access invalid')
 synthesis=value.get('synthesis',{})
 if not isinstance(synthesis,dict):synthesis={};errors.append('synthesis object required')
 for field in ['benefit_scope','contrary_evidence','bias_and_overlap','safety_and_interactions','retention_assessment','regulatory_and_quality_gaps','next_falsifiable_step']:
  if not text(synthesis.get(field)):errors.append('synthesis.'+field+' required')
 retained=synthesis.get('retention_status')
 if retained not in ['not_measured','decline_after_cessation','retained_task_only','retained_broad_claim_needs_review']:errors.append('Explicit retention_status required')
 if retained=='retained_broad_claim_needs_review':
  for field in ['washout_justification','active_metabolite_tissue_assessment','withdrawal_practice_controls','untrained_domain_followup','daily_life_followup','independent_replication_limits']:
   if not text(synthesis.get(field)):errors.append('synthesis.'+field+' required for retained broad claim')
 if value.get('execution_status') not in ['source_audit','protocol_not_run','analysis_run']:errors.append('execution_status invalid')
 if value.get('execution_status')=='analysis_run':
  artifacts=value.get('analysis_artifacts')
  if not isinstance(artifacts,list) or not artifacts:errors.append('analysis_artifacts with permitted URI and SHA256 required')
  else:
   for a in artifacts:
    if not isinstance(a,dict) or not text(a.get('uri')) or not re.fullmatch('[0-9a-f]{64}',str(a.get('sha256',''))):errors.append('Each analysis artifact needs uri and SHA256')
 return errors
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('audit',type=Path);a=p.parse_args();data=json.loads(a.audit.read_text(encoding='utf-8'));protocol=json.loads((STATIC/'data/compound-route.json').read_text(encoding='utf-8'));errors=validate(data,set(protocol['tasks']));print(json.dumps({'complete':not errors,'errors':errors,'scientific_status':'unreviewed','promotes_progress':False,'note':'Checks declared structure only. It cannot verify source truth, intervention safety, chemical identity, expertise, efficacy or clinical authorization.'},indent=2));raise SystemExit(bool(errors))
if __name__=='__main__':main()
