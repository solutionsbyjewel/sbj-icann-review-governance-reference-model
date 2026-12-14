"""Authorized three-layer reference engine; deterministic, fail closed."""
import re, collections
P='published'; D='derived-from-published-source'; Y='synthetic-illustrative'; M='not recorded in source'
MAP={'effective':'effective','effective (as much as possible)':'effective_qualified','insufficient information to assess':'insufficient_information','insufficient information':'insufficient_information','partially effective':'partially_effective','not effective':'not_effective','not applicable':'not_applicable'}
REASON='SBJ evidence standard: not met — outcome, measure or baseline not recorded at approval.'
FIELDS=('problem_statement_and_finding','intended_outcome','measure_and_baseline','accountable_owner','cost_and_resources')
def normalize(s):
    if not isinstance(s,str): raise ValueError('Missing effectiveness wording')
    # Only terminal formatting punctuation, capitalization and whitespace; preserve parentheses and internal semantics.
    key=' '.join(s.strip().rstrip('.;:!?').split()).casefold()
    if key not in MAP: raise ValueError(f'Unauthorized wording: {s!r}')
    return MAP[key]
def derive(v,method): return {'value':v,'provenance':D,'method':method}
def validate_historical(x):
    # No lifecycle assignment from historical ratings. Test only evidence documented in the historical approval record.
    missing=[k for k in ('intended_outcome','measure_and_baseline') if not x['c2'][k]['value']]
    if x['acceptance_criteria']['value'] is None: missing.append('acceptance_criteria')
    if x['published_outcome_result']['value'] is None: missing.append('published_outcome_result')
    if not missing: raise ValueError('Unexpected approval evidence; requires explicit review before classifying historical records')
    return derive({'evidence_standard':'not met','lifecycle_state':None,'confirmed_effective':False,'missing':missing,'explanation':REASON},'C1/C2 prospective evidence test; no retrospective judgment of ATRT3 ratings')
def run(raw,expected):
    got=collections.defaultdict(list); out=[]; errors=[]; seen=set()
    expected_by={i:k for k,ids in expected.items() for i in ids}
    if len(expected_by)!=46 or sum(map(len,expected.values()))!=46: raise ValueError('Invalid authorized expectation file')
    for x in raw:
        i=x['id']['value']; e=x['effectiveness'];
        if i in seen: errors.append((i,e['value'],e['page'],'duplicate'))
        seen.add(i)
        try: cat=normalize(e['value'])
        except ValueError as err: errors.append((i,e['value'],e['page'],str(err))); continue
        got[cat].append(i)
        if expected_by.get(i)!=cat: errors.append((i,e['value'],e['page'],f'actual={cat}; expected={expected_by.get(i)}'))
        out.append({'id':x['id'],'group':x['group'],'layer1':{'implementation':x['implementation'],'effectiveness':e},'layer2':derive({'category':cat,'effectiveness_applicable':cat!='not_applicable','unassessable':cat=='insufficient_information'},'Authorized Layer 2 rules dated 2026-12-13'),'layer3':validate_historical(x),'c2':x['c2'],'acceptance_criteria':x['acceptance_criteria'],'published_outcome_result':x['published_outcome_result'],'notes':x['notes'],**({'anchor_rationale':x['anchor_rationale']} if 'anchor_rationale' in x else {})})
    for i in sorted(set(expected_by)-seen): errors.append((i,None,None,'missing expected record'))
    if len(raw)!=46: errors.append(('dataset',None,None,f'expected 46 records, got {len(raw)}'))
    if errors: raise ValueError(f'STOP: {errors}')
    return out, {k:len(got[k]) for k in expected}

def lifecycle_gate(record, requested):
    """Prospective synthetic gate. Invalid or absent inputs fail closed."""
    from datetime import date
    import math
    if not isinstance(record,dict) or record.get('kind')!=Y:
        return False,['historical lifecycle promotion prohibited']
    if requested not in ('not started','in progress','implemented','confirmed effective'):
        return False,['unknown lifecycle state']
    if requested in ('not started','in progress'): return True,[]
    errors=[]
    def nonblank(v): return isinstance(v,str) and bool(v.strip())
    def numeric(v): return type(v) is int or (type(v) is float and math.isfinite(v))
    def valid_date(v):
        if not isinstance(v,str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}',v): return None
        try: return date.fromisoformat(v)
        except ValueError: return None
    def check(ok,label):
        if not ok: errors.append(label)
    approval=record.get('approval_record')
    required=('rationale','evidence','community_input','conditions','accountable_owner','reassessment_trigger_or_date')
    check(isinstance(approval,dict) and approval.get('decision') in ('approve','approve with conditions') and all(nonblank(approval.get(k)) for k in required) and isinstance(approval.get('target_dates'),list) and bool(approval['target_dates']) and all(nonblank(x) for x in approval['target_dates']), 'invalid Board approval record')
    for k in ('intended_outcome','measure','delivery_evidence'):
        check(nonblank(record.get(k)),k)
    criteria=record.get('acceptance_criteria')
    check(isinstance(criteria,list) and bool(criteria) and all(nonblank(x) for x in criteria),'acceptance_criteria')
    check(record.get('accepted_delivery') is True,'accepted_delivery')
    dates={k:valid_date(record.get(k)) for k in ('baseline_date','approval_date')}
    for k,v in dates.items(): check(v is not None,k)
    if all(dates.values()): check(dates['baseline_date']<=dates['approval_date'],'approval chronology')
    # This worked example uses a percentage of participants; other units are outside its scope.
    check(record.get('unit')=='%','invalid unit')
    n=record.get('denominator'); denom_ok=type(n) is int and 0<n<=2**53-1
    check(denom_ok,'invalid denominator')
    def percentage(k,observed=False):
        v=record.get(k); ok=numeric(v) and 0<=v<=100
        check(ok,'invalid '+k)
        if ok and observed and denom_ok:
            check(math.isclose(v*n/100,round(v*n/100),rel_tol=0,abs_tol=1e-9),'fractional participant count: '+k)
        return ok
    percentage('baseline',True); target_ok=percentage('target')
    if requested=='confirmed effective':
        for k in ('period_end','measurement_date','publication_date'):
            dates[k]=valid_date(record.get(k));check(dates[k] is not None,k)
        if all(dates.values()): check(dates['baseline_date']<=dates['approval_date']<dates['period_end']<=dates['measurement_date']<=dates['publication_date'],'chronology')
        check(nonblank(record.get('published_result')),'published_result')
        latest_ok=percentage('latest',True)
        if latest_ok and target_ok: check(record['latest']>=record['target'],'target not met')
    return not errors,errors
