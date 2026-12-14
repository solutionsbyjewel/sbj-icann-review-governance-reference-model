from pathlib import Path
import json,csv,collections,html,sys,base64
from engine import run,normalize,REASON,D,Y,M,lifecycle_gate
R=Path(__file__).resolve().parents[1]; DATA=R/'data'
def load(n):return json.loads((DATA/n).read_text())
def dump(n,v):(DATA/n).write_text(json.dumps(v,indent=2,ensure_ascii=False)+'\n')
def text(n,v):(R/n).write_text(v.rstrip()+'\n')
raw=load('historical-transcription.json'); expected=load('authorized-expected-assignments.json')
rows,counts=run(raw,expected) # fail before writing outputs
app=len(rows)-counts['not_applicable']; exc=load('source-exceptions.json'); syn=load('synthetic-records.json'); agg=load('published-aggregates.json')
impl=collections.Counter((x['layer1']['implementation']['value'] or 'unresolved').rstrip('.').casefold() for x in rows)
assert impl=={'implemented':24,'partially implemented':13,'not implemented':8,'unresolved':1},impl
l3=collections.Counter(x['layer3']['value']['evidence_standard'] for x in rows)
summary={'historical_total':len(rows),'applicable_effectiveness_denominator':app,'layer2':counts,'layer3':dict(l3),'confirmed_effective':sum(x['layer3']['value']['confirmed_effective'] for x in rows),'implementation_reconciliation':dict(impl),'record_assignment_mismatches':0,'provenance':D}
dump('atrt2.json',rows);dump('validation-summary.json',summary)
with (DATA/'atrt2.csv').open('w',newline='') as f:
 w=csv.writer(f); w.writerow(['recommendation','group','implementation_verbatim','implementation_page','effectiveness_verbatim','effectiveness_page','source','effectiveness_source_label','layer1_provenance','implementation_provenance','layer2_category','applicable','layer2_provenance','layer3_evidence_standard','layer3_lifecycle_state','layer3_reason','layer3_provenance']+[k for k in raw[0]['c2']]+['acceptance_criteria','published_outcome_result'])
 for x in rows:
  i=x['layer1']['implementation'];e=x['layer1']['effectiveness']; a=x['layer2'];b=x['layer3'];w.writerow([x['id']['value'],x['group']['value'],i['value'],i['page'],e['value'],e['page'],e['source'],e.get('source_label',''),e['provenance'],i['provenance'],a['value']['category'],a['value']['effectiveness_applicable'],a['provenance'],b['value']['evidence_standard'],b['value']['lifecycle_state'],b['value']['explanation'],b['provenance']]+[v['provenance'] for v in x['c2'].values()]+[x['acceptance_criteria']['provenance'],x['published_outcome_result']['provenance']])
labels={'effective':'Effective','effective_qualified':'Effective, qualified','partially_effective':'Partially effective','not_effective':'Not effective','insufficient_information':'Insufficient information','not_applicable':'Not applicable'}
report='''# Annual Reviews Implementation Report — illustrative format

Historical ATRT3 assessments reproduced in the corrected 2024 report. The prospective SBJ evidence test is separate. No historical lifecycle state or current outcome is asserted. Missing structured approval evidence is recorded as such; the assessment does not establish that information never existed elsewhere. All 46 records are retained.

| ID | Implementation (published) | Effectiveness (published) | Layer 2 (derived) | Layer 3 (derived) | Latest measured value / corrective action / owner | Source |
|---|---|---|---|---|---|---|
'''
for x in rows:
 i=x['layer1']['implementation']; e=x['layer1']['effectiveness'];report+=f"| {x['id']['value']} | {i['value'] or M} | {e['value']} | {x['layer2']['value']['category']} | evidence standard not met; state unassigned | {M} | [implementation p. {i['page']}]({i['source']}#page={i['page']}); [effectiveness p. {e['page']}]({e['source']}#page={e['page']}) |\n"
report+='\n## Synthetic, illustrative — reporting through deferral\n\n| ID | Decision | State | Measure | Latest | Target | Corrective action | Owner |\n|---|---|---|---|---|---|---|---|\n'
for x in syn['recommendations']:
 for m in x['metrics']['value']: report+=f"| {x['id']['value']} | {x['decision']['decision']['value']} | {x['state']['value']} | {m['measure']} | {m['latest']} {m['unit']} | {m['target']} {m['unit']} | {m['corrective_action']} | {m['owner']} |\n"
text('reports/annual-report.md',report)
inv=collections.Counter(x['layer1']['effectiveness']['value'] for x in rows)
validation='''# Three-layer validation — V1.1.2 — Official release

Authorized rules dated 13 December 2026. Derived counts are reproducible using `python scripts/build.py`. Every row assignment is compared with the independent owner-approved ID list. Unknown wording and mismatches stop generation.

| Layer 2 | Count | Share of 43 applicable |
|---|---:|---:|
'''
for k,v in counts.items(): validation+=f'| {k} | {v} | {v/app:.2%} |\n' if k!='not_applicable' else f'| {k} | {v} | Excluded |\n'
validation+='\nTotal 46; applicable 43; zero assignment mismatches. Layer 3: 46 evidence standard not met; zero confirmed effective; no historical lifecycle states assigned. The prospective standard does not adjudicate ATRT3 assessments.\n\n## Exact wording inventory (Layer 1)\n\n| Wording | Count |\n|---|---:|\n'+''.join(f'| {k} | {v} |\n' for k,v in sorted(inv.items()))+'\n## Outstanding release gates\n\nPublic deployment and live GitHub Pages verification require executive authorization. Independent human transcription and browser/device review are separate from automated tests.\n'
text('reports/validation.md',validation)
text('reports/traceability.md','''# C1–C7 traceability — V1.1.2

| Requirement | Component | Verification |
|---|---|---|
| C1 | Three separate layers; lifecycle gate and SYN-1 branches | Historical state unassigned; acceptance and outcome evidence gates; negative tests |
| C2 | Five approval fields and missing provenance | Historical null values; synthetic field population |
| C3 | Synthetic expert record | Interest and terms, publication date, recusal |
| C4 | Decision schema and synthetic Board record | Mandatory decision fields and conditions |
| C5 | Pilot CIP | Baseline precedes review; target and accountable owner |
| C6 | Annual report | All records retained; synthetic deferral and corrective owner |
| C7 | SYN-PQC | Standing SSR scope; deprecation trigger; NIST reference milestones separate |
| Executive presentation (C1–C7) | Plain-language briefing, four-step roadmap and printable reference | Static content, navigation, print and scope-regression checks |
| Integrity | Reconciliation register, exact wording inventory, expected IDs | 46 records; 24/13/8 plus unresolved; all six category assignments |

Scrum acceptance criteria and Six Sigma DMAIC: define, measure, analyze, improve, control. The scope remains C1–C7; no causal institutional ranking is asserted.
''')
text('README.md','''# SBJ Reference Model for ICANN Review Implementation and Effectiveness Governance

V1.1.2 — Official release | Solutions by Jewel, a global AI governance firm.
Jewel Darlington, Chief AI Governance Officer & Founder. [solutionsbyjewel.com](https://solutionsbyjewel.com/)

Independent reference model by Solutions by Jewel; not affiliated with or endorsed by ICANN. Supporting exhibit for the Review of Reviews Second Draft Report comment. Historical data reproduce ATRT3 assessments; synthetic examples are illustrative and establish no ICANN decisions, metrics, budgets or obligations.

## Three analytical layers

1. Historical assessments preserve wording, capitalization and punctuation, with page references. Missing categorical implementation assessment remains null.
2. Normalization uses the six authorized semantic categories. Qualified effectiveness remains distinct; insufficient information and not effective remain distinct. Three not-applicable records are excluded from effectiveness denominators. All 46 remain in the dataset.
3. The proposed SBJ evidence standard tests recorded approval-time outcome, measure and baseline, and accepted delivery criteria. All 46 historical records lack the structured evidence required by this model. Historical lifecycle states remain unassigned; zero real rows meet the confirmed-effective gate. This prospective test makes no determination about the correctness of ATRT3's assessments.

Provenance: published; derived-from-published-source (including deterministic SBJ tests); synthetic-illustrative; not recorded in source. Synthetic examples are excluded from historical statistics. See [data sources](DATA_SOURCES.md), [integrity register](reports/source-integrity-report.md), [validation](reports/validation.md), [annual report](reports/annual-report.md), [pilot CIP](reports/pilot-cip.md) and [traceability](reports/traceability.md).

## Reproduce

Install dependencies using `python -m pip install -r requirements.txt`. Run `python scripts/build.py` then `python -m unittest discover -s tests`. The generator fails before emitting outputs on unauthorized wording, missing records or mismatched category assignments. Open `dashboard/index.html` in a browser. The self-contained dashboard uses no external JavaScript and embeds data for offline review. The original data and expected ID assignments are separate fixtures.

C1–C7 coverage is documented in the traceability matrix. The source-integrity amendment retains all reported aggregate totals and reconciliation discrepancies without imputing an implementation rating. The published SBJ AI Decision Record v2.0 provides a conceptual reference for accountable decisions and reassessment.

## Executive decision support

The dashboard opens with a plain-language briefing and [SBJ Executive Decision Roadmap for ICANN Review Recommendations](reports/executive-decision-roadmap.html), adapted from the [published Executive AI Governance Decision Matrix](https://solutionsbyjewel.com/executive-ai-governance-decision-matrix) and informed by the published AI Decision Record v2.0. The four executive steps support C1–C7; implementation, measurement and reassessment follow the decision as applicable. The original matrix, historical data and executable controls remain unchanged. The roadmap is printable as a one-page browser document; a [one-page PDF](reports/executive-decision-roadmap.pdf) is included for Board reference.

## Visual identity

Dashboard colors are taken from the saved SBJ website source `index-sbj-final.html` (August 2026), including the ten CSS color tokens. Typography uses Instrument Serif, IBM Plex Sans and IBM Plex Mono with local fallback fonts. The text brand link avoids inventing or substituting a logo. Live production CSS and logo equivalence and external webfont loading remain unverified. The dashboard remains usable offline.

## Rights and release

Copyright 2026 Solutions by Jewel. All rights reserved for original SBJ material. Third-party rights remain with their respective holders. Executive approval is required before public release.
''')
# Remove outdated data source wording and reports.
p=R/'DATA_SOURCES.md'; s=p.read_text().replace('Source labels retain capitalization and wording; terminal sentence punctuation and line wraps are excluded.','Assessment wording retains capitalization and terminal punctuation; layout line wraps are joined. The two mislabeled effectiveness assessments retain their original labels.');p.write_text(s)
p=R/'reports/source-integrity-report.md';s=p.read_text(); print('integrity report old:',s[:1300]);
text('reports/source-integrity-report.md','# Source Integrity and Reconciliation Register\n\nPublished aggregate (2024 p. 4): 25 implemented, 13 partially implemented, 8 not implemented. Row-level transcription: 24 implemented, 13 partially implemented, 8 not implemented, 1 without a categorical rating. No imputation. All discrepancy descriptions below are derived from published sources.\n\n| Exception | Record | Description | Source |\n|---|---|---|---|\n'+''.join(f"| {x['id']} | {x['record']} | {x['description']} | [p. {x['page']}]({x['source']}#page={x['page']}) |\n" for x in exc))
# Generate self-contained HTML from template, avoiding script closing injection.
payload=json.dumps({'rows':rows,'summary':summary,'synthetic':syn,'exceptions':exc,'aggregates':agg,'labels':labels,'csv':(DATA/'atrt2.csv').read_text()},ensure_ascii=False).replace('</','<\\/')
# Render the eight published source entries in static HTML so previews with scripting disabled retain them.
def aggregate_markup(x):
 e=html.escape
 source_title='Corrected implementation report (2024)' if '09feb24' in x['source'] else 'ATRT3 Final Report (2020)'
 title=x.get('group','Published aggregate')
 return (f'<p class="aggregate-entry"><strong>{e(title)} · {e(source_title)}</strong>'
         f'Implemented: {x["implemented"]} · Partially implemented: {x["partial"]} · Not implemented: {x["not_implemented"]} · '
         f'<a href="{e(x["source"],quote=True)}#page={x["page"]}">p. {x["page"]}</a><span class="prov">published</span></p>')
aggregate_html=''.join(aggregate_markup(x) for x in agg)
page=(R/'dashboard/template.html').read_text().replace('__PAYLOAD__',payload).replace('__AGGREGATES__',aggregate_html).replace('__ROADMAP_DOWNLOAD__','data:text/html;base64,'+base64.b64encode((R/'reports/executive-decision-roadmap.html').read_bytes()).decode())
text('dashboard/index.html',page);text('index.html',page)
print(json.dumps(summary,indent=2))
