"""Re-verify stored trace/architecture evidence against original logs/source.
Scope: CS1 UCRAS, CS2 SHEMS and CS4 CKMS.
Inputs are the previously verified evidence files in this directory; every excerpt
is checked again against the original result/source files before it is kept.
"""
from pathlib import Path
import json,hashlib
HERE=Path(__file__).resolve().parent
CASES={'cs1_ucras','cs2_shems','cs4_ckms'}
def in_scope(path):return any(f'/{c}/' in str(path) for c in CASES)
prev=json.loads((HERE/'trace_audit_verified.json').read_text())
architecture=json.loads((HERE/'architecture_audit_verified.json').read_text())
# Names define observational mechanisms, not attributable causal shares.
modes=prev['mode_definitions']
trace=[r for r in prev['worst10'] if r['case'] in CASES]
verified=0
for r in trace:
    for e in r['excerpts']:
        raw=json.loads(Path(e['file_path']).read_text().splitlines()[e['jsonl_line']-1])
        assert raw['seq']==e['seq'] and raw['actor']==e['actor'] and raw['task_id']==e['task']
        val=raw['response_content'] if e['field']=='response_content' else raw['request']['messages'][-1]['content']
        assert val==e['verbatim'],(r['case'],r['task'],e['label'])
        verified+=1
    ae=r['artifact_evidence']
    assert Path(ae['after_file_path']).read_text()==ae['after_verbatim']
    assert Path(ae['baseline_file_path']).read_text()==ae['baseline_verbatim']
# Correction: SHEMS T5 uses first-valid fallback, not the last rejected producer.
r=next(r for r in trace if r['case']=='cs2_shems' and r['task']=='T5')
e=next(e for e in r['excerpts'] if e['label']=='before_controller_last_worker_artifact')
cs=[json.loads(l) for l in Path(e['file_path']).read_text().splitlines()]
a=next(c for c in cs if c['seq']==21)
q=next(c for c in cs if c['seq']==31)
shown=q['request']['messages'][-1]['content'].split('### Newly produced Java Implementation\n')[1].split('\n\nIf the new artifact')[0]
assert a['response_content'].strip()==shown
assert 'correction' in r and any(x['label']=='actual_precontroller_first_valid_fallback' and x['verbatim']==a['response_content'] for x in r['excerpts'])
architecture['manifests']=[m for m in architecture['manifests'] if in_scope(m['path'])]
architecture['recorded_calls']=[m for m in architecture['recorded_calls'] if in_scope(m['path'])]
architecture['manifest_count']=len(architecture['manifests'])
sourcechecks=0
for f in architecture['findings']:
    for e in f['evidence']:
        content='\n'.join(Path(e['path']).read_text().splitlines()[e['start_line']-1:e['end_line']])
        assert content==e['excerpt'],(e['path'],e['start_line'])
        sourcechecks+=1
counts={c:{m:sum(m in r['modes_confirmed'] for r in trace if r['pair'].startswith(c)) for m in modes} for c in ['C3','C4']}
denominators={c:sum(r['pair'].startswith(c) for r in trace) for c in ['C3','C4']}
# Independently check all selected platform trajectories have identical requests/responses.
platform_checks=[]
def norm(c):
    req=c['request'];response=c.get('response_content')
    if response is None:response=((c.get('response') or {}).get('message') or {}).get('content','')
    # Hermes labels controller-forced revisions as producer; compare content, not logger labels.
    return (c['task_id'],req.get('model'),req.get('messages'),req.get('options'),response)
proj=HERE.parents[1]
for cfg,case in sorted(set((r['pair'].split('-')[0],r['case']) for r in trace)):
    name={'C3':'c3_heterogeneous_controller','C4':'c4_homogeneous_controller'}[cfg]
    ca=sorted((proj/'controlleragent/results_crewai'/name/case).glob('seed1-*/model_calls.jsonl'))[-1]
    he=sorted((proj/'controlleragent-hermes/results_hermes'/name/case).glob('seed1-*/model_calls.jsonl'))[-1]
    a=[norm(json.loads(l)) for l in ca.read_text().splitlines()];b=[norm(json.loads(l)) for l in he.read_text().splitlines()]
    assert a==b,(cfg,case)
    platform_checks.append({'config':cfg,'case':case,'calls':len(a),'normalized_requests_and_responses_identical':True})
# Read back original source hashes; the analysis leaves frozen sources unchanged.
hashes=json.loads((HERE/'source_hashes.json').read_text())
assert all(in_scope(x['path']) for x in hashes)
assert all(hashlib.sha256(Path(x['path']).read_bytes()).hexdigest()==x['sha256'] for x in hashes)
out={'excerpts_verified':verified,'source_excerpts_verified':sourcechecks,'original_sources_unchanged':len(hashes),'mode_definitions':modes,'counts_confirmed':counts,'denominators':denominators,'platform_trace_checks':platform_checks,'worst10':trace}
(HERE/'trace_audit_verified.json').write_text(json.dumps(out,indent=2))
(HERE/'architecture_audit_verified.json').write_text(json.dumps(architecture,indent=2))
print('Verified',verified,'trace excerpts;',sourcechecks,'source excerpts;',len(hashes),'source hashes unchanged')
print('COUNTS',json.dumps(counts),'DENOMINATORS',denominators)
print('SHARED PLATFORM TRAJECTORIES',platform_checks)
