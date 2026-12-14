import unittest,json,copy,csv,sys,collections,subprocess
from pathlib import Path
import jsonschema
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'scripts'))
from engine import run,normalize,lifecycle_gate,REASON,D
load=lambda n:json.loads((R/'data'/n).read_text())
raw=load('historical-transcription.json');expected=load('authorized-expected-assignments.json');rows=load('atrt2.json');syn=load('synthetic-records.json');summ=load('validation-summary.json')
class ModelTests(unittest.TestCase):
 def test_all_assignments(self):
  actual,counts=run(raw,expected);self.assertEqual(actual,rows);self.assertEqual(counts,{k:len(v) for k,v in expected.items()});self.assertEqual(sum(counts.values()),46)
 def test_unknown_stops(self):
  a=copy.deepcopy(raw);a[0]['effectiveness']['value']='Mostly effective.'
  with self.assertRaisesRegex(ValueError,'STOP.*Unauthorized wording'):run(a,expected)
 def test_known_wrong_assignment_stops(self):
  a=copy.deepcopy(raw);a[0]['effectiveness']['value']='Effective.'
  with self.assertRaisesRegex(ValueError,'STOP.*actual=effective'):run(a,expected)
 def test_equal_counts_wrong_assignments_stop(self):
  a=copy.deepcopy(raw);j=next(i for i,x in enumerate(a) if x['id']['value']=='6.1b');a[0]['effectiveness']['value'],a[j]['effectiveness']['value']=a[j]['effectiveness']['value'],a[0]['effectiveness']['value']
  with self.assertRaisesRegex(ValueError,'STOP'):run(a,expected)
 def test_duplicate_stops(self):
  with self.assertRaisesRegex(ValueError,'STOP'):run(raw+[raw[0]],expected)
 def test_anchor_verbatim(self):
  a=rows[0];self.assertEqual(a['layer1']['implementation']['value'],'Partially Implemented.');self.assertEqual(a['layer1']['effectiveness']['value'],'Insufficient information to assess.');self.assertEqual(a['layer1']['effectiveness']['page'],4);self.assertEqual(a['anchor_rationale']['value'],'no detailed data is available to support this as required in the recommendation.')
 def test_citations(self):
  for a in rows:
   for f in a['layer1'].values():self.assertTrue(f['source'].startswith('https://'));self.assertTrue(4<=f['page']<=47)
 def test_impl_reconciliation(self):
  c=collections.Counter((a['layer1']['implementation']['value'] or 'unresolved').rstrip('.').casefold() for a in rows);self.assertEqual(c,{'implemented':24,'partially implemented':13,'not implemented':8,'unresolved':1});self.assertIsNone(next(a for a in rows if a['id']['value']=='4')['layer1']['implementation']['value'])
 def test_exceptions(self):
  for i,p,v in [('7.2',34,'Not Effective.'),('10.1',38,'Partially Effective.')]:
   a=next(a for a in rows if a['id']['value']==i)['layer1']['effectiveness'];self.assertEqual((a['page'],a['value']),(p,v));self.assertIn('implementation assessment',a['source_label'].lower());self.assertTrue(any(x['record']==i and x['page']==p for x in load('source-exceptions.json')))
 def test_denominator(self):
  self.assertEqual(sum(a['layer2']['value']['effectiveness_applicable'] for a in rows),43);self.assertEqual(sum(a['layer2']['value']['unassessable'] for a in rows),12);self.assertEqual(summ['applicable_effectiveness_denominator'],43)
 def test_semantics(self):
  self.assertEqual(normalize('effective.'),'effective');self.assertEqual(normalize('Effective (as much as possible).'),'effective_qualified');self.assertEqual(normalize('Insufficient Information.'),'insufficient_information');self.assertNotEqual(normalize('Not Effective.'),normalize('Insufficient Information.'))
 def test_no_historical_promotion(self):
  for a in rows:
   l=a['layer3']['value'];self.assertEqual(l['explanation'],REASON);self.assertEqual(l['evidence_standard'],'not met');self.assertIsNone(l['lifecycle_state']);self.assertFalse(l['confirmed_effective']);self.assertFalse(lifecycle_gate(a,'confirmed effective')[0]);self.assertEqual(a['layer2']['provenance'],D);self.assertEqual(a['layer3']['provenance'],D)
 def test_historical_schema(self):
  s=json.loads((R/'schema/recommendation.schema.json').read_text())
  for a in rows:jsonschema.validate(a,s)
  a=copy.deepcopy(rows[0]);a['layer3']['value']['confirmed_effective']=True
  with self.assertRaises(jsonschema.ValidationError):jsonschema.validate(a,s)
 def test_synthetic_schema(self):
  s=json.loads((R/'schema/synthetic-recommendation.schema.json').read_text())
  for a in syn['recommendations']:jsonschema.validate(a,s)
 def test_decision_required(self):
  s=json.loads((R/'schema/decision.schema.json').read_text());a=copy.deepcopy(syn['recommendations'][0]['decision']);jsonschema.validate(a,s);del a['accountable_owner']
  with self.assertRaises(jsonschema.ValidationError):jsonschema.validate(a,s)
 def test_csv_json(self):
  with (R/'data/atrt2.csv').open() as f: a=list(csv.DictReader(f))
  self.assertEqual(len(a),46)
  for c,x in zip(a,rows):self.assertEqual(c['recommendation'],x['id']['value']);self.assertEqual(c['effectiveness_verbatim'],x['layer1']['effectiveness']['value']);self.assertEqual(c['layer2_category'],x['layer2']['value']['category']);self.assertEqual(c['layer3_lifecycle_state'],'')
 def test_synthetic_exclusion(self):self.assertTrue(all(not x['id']['value'].startswith('SYN') for x in rows));self.assertEqual(summ['historical_total'],46)
 def test_positive_and_negative_gates(self):
  x={'kind':'synthetic-illustrative','approval_record':{k:v['value'] for k,v in syn['recommendations'][0]['decision'].items()},'intended_outcome':'Improve proficiency','measure':'rubric proficiency','baseline_date':'2027-01-01','acceptance_criteria':['approved rubric'],**syn['recommendations'][0]['positive_outcome_branch']['value']}
  self.assertTrue(lifecycle_gate(x,'confirmed effective')[0])
  for k,v in [('accepted_delivery',False),('baseline',None),('delivery_evidence',None),('published_result',''),('latest',70),('measurement_date','2027-06-01'),('denominator',0)]:
   z={**x,k:v};self.assertFalse(lifecycle_gate(z,'confirmed effective')[0],k)
  self.assertFalse(lifecycle_gate({**x,'accepted_delivery':False},'implemented')[0])
 def test_adversarial_evidence(self):
  x={'kind':'synthetic-illustrative','approval_record':{k:v['value'] for k,v in syn['recommendations'][0]['decision'].items()},'intended_outcome':'Improve proficiency','measure':'rubric proficiency','baseline_date':'2027-01-01','acceptance_criteria':['approved rubric'],**syn['recommendations'][0]['positive_outcome_branch']['value']}
  cases=[('approval_record',{}),('latest',150),('baseline_date','2027-02-30'),('published_result',False),('latest',82.5),('target',-1),('denominator',20.5),('denominator',True),('latest',True),('latest',float('nan')),('latest',float('inf')),('baseline',-5),('target',101),('approval_record',{'decision':'defer'}),('published_result','  '),('acceptance_criteria',[' ']),('approval_date','20270101'),('period_end','2027-01-01'),('unit','count'),('latest','85')]
  self.assertTrue(lifecycle_gate(x,'confirmed effective')[0])
  for key,value in cases:
   with self.subTest(key=key,value=value): self.assertFalse(lifecycle_gate({**x,key:value},'confirmed effective')[0])
  for k in ('approval_record','baseline_date','denominator','acceptance_criteria'):
   self.assertFalse(lifecycle_gate({**x,k:None},'implemented')[0])
  for value in (0,5,75,80,85,100):
   self.assertEqual(lifecycle_gate({**x,'latest':value},'confirmed effective')[0],value>=80)
 def test_deferral_report(self):
  a=syn['recommendations'][1];self.assertEqual(a['decision']['decision']['value'],'defer');self.assertTrue(all(m['corrective_action'] and m['owner'] for m in a['metrics']['value']));self.assertIn('SYN-PQC | defer',(R/'reports/annual-report.md').read_text())
 def test_cip_expert(self):
  a=syn['pilot_cip'];self.assertLess(a['baseline_date']['value'],a['review_date']['value']);self.assertTrue(a['criteria']['value']);self.assertTrue(syn['independent_expert']['statement_of_interest']['value']);self.assertTrue(syn['independent_expert']['terms_of_engagement']['value'])
 def test_dashboard_payload(self):
  h=(R/'index.html').read_text();p=h.split('<script id="payload" type="application/json">')[1].split('</script>')[0];a=json.loads(p);self.assertEqual(a['rows'],rows);self.assertEqual(a['summary'],summ);self.assertEqual(h,(R/'dashboard/index.html').read_text())
if __name__=='__main__':unittest.main(verbosity=2)
