"""Independent statistics, inventory, duplicate and request/response audit.
Run with system Python (scipy). All primary metrics use original evaluation.json.
"""
from pathlib import Path
import json, math, statistics as st, itertools, csv, hashlib
from collections import Counter, defaultdict
from scipy.stats import t
HERE=Path(__file__).resolve().parent
PROJECT=HERE.parents[1]
CFG={'C1':'c1_homogeneous','C2':'c2_heterogeneous','C3':'c3_heterogeneous_controller','C4':'c4_homogeneous_controller'}
ROOTS={'CrewAI':PROJECT/'controlleragent/results_crewai','Hermes':PROJECT/'controlleragent-hermes/results_hermes'}
ART={'T1':'T1_use_case_model.md','T2':'T2_use_case_spec.md','T3':'T3_domain_model.md','T4':'T4_design_model.md','T5':'T5_implementation.md','T6':'T6_tests.md'}
def stats(x):
    n=len(x); m=st.mean(x); sd=st.stdev(x) if n>1 else None
    h=float(t.ppf(.975,n-1))*sd/math.sqrt(n) if n>1 else None
    return {'n':n,'mean':m,'sd':sd,'ci_lo':m-h if h is not None else None,'ci_hi':m+h if h is not None else None}
def perm(d):
    return sum(abs(sum(a*b for a,b in zip(sign,d)))>=abs(sum(d))-1e-10 for sign in itertools.product([-1,1],repeat=len(d)))/(2**len(d))
def response(c):
    return c.get('response_content') if c.get('response_content') is not None else ((c.get('response') or {}).get('message') or {}).get('content','')
def norm(c):
    q=c['request']; return {'model':q.get('model'),'messages':q.get('messages'),'options':q.get('options')},response(c)
def first(a,b):
    for i,(x,y) in enumerate(zip(a,b)):
        qx,rx=norm(x);qy,ry=norm(y)
        if qx!=qy or rx!=ry:
            return {'line':i+1,'task_a':x['task_id'],'task_b':y['task_id'],'actor_a':x['actor'],'actor_b':y['actor'],'request_identical':qx==qy,'response_identical':rx==ry,'response_lengths':[len(rx or ''),len(ry or '')]}
    return {'identical_prefix':True,'lengths':[len(a),len(b)]}
rows=[]; runs={}; inventories=[]; manifests=[]
for platform,root in ROOTS.items():
    for cfg,name in CFG.items():
        for case in sorted((root/name).iterdir()):
            if not case.is_dir():continue
            evaluated=sorted(rd for rd in case.glob('seed*-*') if (rd/'evaluation.json').exists())
            # Use the latest evaluated run per cell, as the published full-batch table does.
            # Keep older pilots in inventory, never count them as independent seed replicates.
            selected=evaluated[-1] if evaluated else None
            for rd in sorted(case.glob('seed*-*')):
                evp=rd/'evaluation.json'
                inventories.append({'platform':platform,'config':cfg,'case':case.name,'run':rd.name,'evaluation_present':evp.exists(),'selected':rd==selected})
                if not evp.exists() or rd!=selected:continue
                ev=json.loads(evp.read_text()); cs=[json.loads(l) for l in (rd/'model_calls.jsonl').read_text().splitlines() if l.strip()]
                rows.append({'platform':platform,'config':cfg,'case':case.name,'seed':ev['seed'],'run':rd.name,'consistency':ev['consistency']*100,'completeness':ev['completeness']*100})
                assert (platform,cfg,case.name) not in runs,'Multiple evaluated runs require explicit selection'
                runs[platform,cfg,case.name]={'rd':rd,'ev':ev,'calls':cs}
                for f in [evp,rd/'trace.json',rd/'model_calls.jsonl',*(rd/'artifacts'/a for a in ART.values()),rd/'controller_ledger.json',rd/'orchestrator_report.json']:
                    if f.exists():manifests.append({'path':str(f),'sha256':hashlib.sha256(f.read_bytes()).hexdigest()})
assert Counter(r['platform'] for r in rows)=={'CrewAI':12,'Hermes':12}
S={};P={}
for platform in ROOTS:
    S[platform]={cfg:{m:stats([r[m] for r in rows if r['platform']==platform and r['config']==cfg]) for m in ['consistency','completeness']} for cfg in CFG}
    P[platform]={}
    for control,base in [('C3','C2'),('C4','C1'),('C4','C2')]:
        cases=sorted(k for p,c,k in runs if p==platform and c==base)
        P[platform][control+'-'+base]={}
        for m in ['consistency','completeness']:
            d=[100*(runs[platform,control,k]['ev'][m]-runs[platform,base,k]['ev'][m]) for k in cases]
            ss=stats(d);ss.update({'per_case':dict(zip(cases,d)),'signflip_p':perm(d),'ci_includes_zero':ss['ci_lo']<=0<=ss['ci_hi']})
            P[platform][control+'-'+base][m]=ss
# Per-task proxy; these are NOT the final primary metrics.
T=json.loads((HERE/'task_level.json').read_text());pairs=[]
for ctl,base in [('C3','C2'),('C4','C1')]:
    for case in sorted(k for p,c,k in runs if p=='CrewAI' and c==base):
        for task in ART:
            a=next(x for x in T if (x['config'],x['case'],x['task'])==(base,case,task))
            b=next(x for x in T if (x['config'],x['case'],x['task'])==(ctl,case,task))
            # Recover exact coverage from integers via ground-truth schema instead of rounded gt_*.
            gtpath=PROJECT/'controlleragent/pipeline/case_studies'/case/'ground_truth.json'
            # Existing 4-decimal coverage suffices within .005pp; retain that precision and identify it.
            aa=(a['gt_concepts']+a['gt_ops'])/2*100; bb=(b['gt_concepts']+b['gt_ops'])/2*100
            pairs.append({'pair':ctl+'-'+base,'case':case,'task':task,'without':aa,'with':bb,'delta':bb-aa,'revision_changed':b.get('changed_by_controller'),'reviewer_approved':b['approved'],'reviewed_after_revision':b.get('re_reviewed_after_revision')})
assert len(pairs)==36
worst=sorted(pairs,key=lambda x:x['delta'])[:10]
platform_identity=[]
for cfg in CFG:
    for case in sorted(k for p,c,k in runs if p=='CrewAI' and c==cfg):
        a,b=runs['CrewAI',cfg,case],runs['Hermes',cfg,case]
        same=[task for task,af in ART.items() if (a['rd']/'artifacts'/af).read_bytes()==(b['rd']/'artifacts'/af).read_bytes()]
        platform_identity.append({'config':cfg,'case':case,'identical_tasks':same,'metrics_identical':all(a['ev'][m]==b['ev'][m] for m in ['consistency','completeness']),'first_call_difference':first(a['calls'],b['calls'])})
precontroller=[]
for ctl,base in [('C3','C2'),('C4','C1')]:
    for case in sorted(k for p,c,k in runs if p=='CrewAI' and c==base):
        a,b=runs['CrewAI',base,case],runs['CrewAI',ctl,case]
        x=[c for c in a['calls'] if c['task_id']=='T1']; y=[c for c in b['calls'] if c['task_id']=='T1']
        precontroller.append({'pair':ctl+'-'+base,'case':case,'first_t1_difference':first(x,y)})
# Exact repeated scores are expected for discrete metrics; check source tables independently.
vals=defaultdict(list)
for r in rows:
    if r['platform']=='CrewAI':
        for m in ['consistency','completeness']:vals[(m,r[m])].append(r['config']+'/'+r['case'])
duplicates=[{'metric':m,'value':v,'cells':cells} for (m,v),cells in vals.items() if len(cells)>1]
with (PROJECT/'controlleragent/verification_crewai/full_batch_results.csv').open() as f:table=list(csv.DictReader(f))
tablechecks=[]
for r in table:
    cfg=next(c for c,n in CFG.items() if n==r['config']); ev=runs['CrewAI',cfg,r['case']]['ev']
    tablechecks.append({'config':cfg,'case':r['case'],'match':all(float(r[m])==ev[m] for m in ['consistency','completeness'])})
assert len(tablechecks)==12 and all(r['match'] for r in tablechecks)
result={'statistics':S,'contrasts':P,'inventory':inventories,'task_pairs':pairs,'worst10':worst,'platform_identity':platform_identity,'t1_comparability':precontroller,'repeated_scores':duplicates,'table_checks':tablechecks}
(HERE/'audit_statistics.json').write_text(json.dumps(result,indent=2))
(HERE/'source_hashes.json').write_text(json.dumps(manifests,indent=2))
for filename,data in [('primary_scores.csv',rows),('task_pairs.csv',pairs)]:
    with (HERE/filename).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(data[0]));w.writeheader();w.writerows(data)
print('Verified inventory:',Counter((r['platform'],r['config']) for r in rows))
print('CrewAI stats:',json.dumps(S['CrewAI'],indent=2))
print('CrewAI contrasts:',json.dumps(P['CrewAI'],indent=2))
print('Worst10:',json.dumps(worst,indent=2))
print('Platform artifact identity:',sum(len(x['identical_tasks']) for x in platform_identity),'/72; metric identity:',sum(x['metrics_identical'] for x in platform_identity),'/12')
print('T1 comparability:',json.dumps(precontroller,indent=2))
