"""Keep compound source-audit work inside the existing Stage 2 entry point."""
import json,re
from pathlib import Path
R=Path(__file__).resolve().parents[1];D=R/'dist' if (R/'dist/index.html').exists() else R
home=D/'index.html';route=D/'compound-route.html'
h=home.read_text(encoding='utf-8');s=route.read_text(encoding='utf-8')
match=re.search(r'<section id="article-audit".*?</section>',s,re.S)
if match:
    content=match.group(0)
    content=content.replace('<section id="article-audit" class="section-pad">','<details id="article-audit" class="stage-two-audit"><summary>Compound research tasks · audit 2,207 source entries</summary><div class="stage-two-audit-body">',1)
    content=content.removesuffix('</section>')+'</div></details>'
    content=content.replace('<span class="kicker">ARTICLE-BY-ARTICLE SOURCE AUDIT</span><h2>Find a gap.<br><em>Let your agent check it.</em></h2>','<h4>Develop the compound route from original evidence</h4>')
    content=content.replace('<h3>Your agent\'s mission</h3>','<h4>Your agent\'s mission</h4>')
    content=content.replace('Audit every cited paper and every substantive claim across the frozen 2,207-entry inventory.','Start with a source audit, then use the evidence to address identity, mechanism, delivery, safety and retained benefit in Stage 2. Audit every cited paper and every substantive claim across the frozen 2,207-entry inventory.')
    content=content.replace('<a href="data/compound-audit.json">','<a href="compound-route.html">Original evidence cases</a><a href="data/compound-audit.json">',1)
    assert 'id="article-audit"' not in h
    old='<div><span class="stage-count" id="stage-advance">'
    assert old in h
    h=h.replace(old,'<div class="stage-two" id="stage-2"><span class="stage-count" id="stage-advance">',1)
    anchor='<a href="programme.html#development">The build-ready pathway</a>'
    assert anchor in h
    h=h.replace(anchor,anchor+content,1)
    s=s[:match.start()]+s[match.end():]
# Remove disconnected promotional sections; keep reference pages as supporting material.
for p,value in [(home,h),(D/'programme.html',(D/'programme.html').read_text(encoding='utf-8'))]:
    value=re.sub(r'<section\b[^>]*><span\b[^>]*>COMPOUND / SUPPLEMENT ROUTE</span>.*?</section>','',value,flags=re.S)
    value=re.sub(r'<section\b[^>]*>\s*(?:<[^>]+>)*[^<]*Which compounds could create a lasting gain\?.*?</section>','',value,flags=re.S)
    # Match the known small appended CTA without consuming unrelated sections.
    value=re.sub(r'<section[^>]*>\s*<span[^>]*>[^<]*</span><h2>Which compounds could create a lasting gain\?</h2>.*?</section>','',value,flags=re.S)
    p.write_text(value,encoding='utf-8')
h=home.read_text(encoding='utf-8')
# Compound work is reached through Stage 2, including from navigation.
h=h.replace('<a href="compound-route.html">Compounds</a>','<a href="#stage-2">Stage 2</a>')
if 'compound-audit.js' not in h:h=h.replace('</body>','<script src="compound-audit-core.js"></script><script src="compound-audit.js"></script></body>')
home.write_text(h,encoding='utf-8')
s=s.replace('href="#article-audit"','href="index.html#article-audit"')
for script in ('compound-audit-core.js','compound-audit.js','agent-state-loader.js'):
    s=s.replace('<script src="'+script+'"></script>','')
route.write_text(s,encoding='utf-8')
for name in ('agents.html','programme.html'):
    p=D/name;v=p.read_text(encoding='utf-8')
    v=re.sub(r'<section class="section-pad"><h2>Continue a source audit\.</h2>.*?</section>','',v,flags=re.S)
    v=v.replace('compound-route.html#article-audit','index.html#article-audit')
    if name=='agents.html':v=v.replace('<summary>Advanced tools and technical documentation</summary>','<summary>Advanced tools and technical documentation</summary><p>Continue compound research under <a href="index.html#article-audit">Stage 2 · Develop an intervention</a>. Copy an audit mission with existing findings and open checks.</p>') if 'Continue compound research under' not in v else v
    p.write_text(v,encoding='utf-8')
# Old bookmarks open the Stage 2 workflow rather than a second copy of the queue.
p=D/'compound-route.js';v=p.read_text(encoding='utf-8')
redirect="if(location.hash==='#article-audit'||location.hash.startsWith('#audit-'))location.replace('index.html'+location.hash);\n"
if "location.replace('index.html'" not in v:v=redirect+v
p.write_text(v,encoding='utf-8')
p=D/'data/compound-route.json';v=json.loads(p.read_text(encoding='utf-8'));v['article_audit']['ui_location']='index.html#article-audit';v['article_audit']['stage']='Stage 2 · Develop an intervention';p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
p=R/'AGENT_CONTRIBUTING.md';v=p.read_text(encoding='utf-8').replace('compound-route.html#article-audit','index.html#article-audit');v=v.replace('## Exhaustive article audits','## Stage 2: exhaustive article audits');p.write_text(v,encoding='utf-8')
p=D/'agent.txt';v=p.read_text(encoding='utf-8');v=v.replace('EXHAUSTIVE COMPOUND ARTICLE AUDIT (2026-12-09)','STAGE 2 · DEVELOP AN INTERVENTION: COMPOUND ARTICLE AUDIT (2026-12-09)')
prefix='These tasks belong to Stage 2 / advance, target MTS-011, within index.html#article-audit. Source audits inform the existing compound development gates; they are not a separate project stage. '
v=v.replace(prefix+prefix,prefix)
if prefix not in v:v=v.replace('Read data/compound-audit.json and research/sean-audit/PROTOCOL.md.',prefix+'Read data/compound-audit.json and research/sean-audit/PROTOCOL.md.')
p.write_text(v,encoding='utf-8')
