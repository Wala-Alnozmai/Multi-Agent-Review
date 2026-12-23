"""Build one findings report plus reusable evidence data, without changing frozen runs."""
from pathlib import Path
import json, statistics as st, csv, re, zipfile
from docx import Document
from docx.shared import Inches,Pt,RGBColor
HERE=Path(__file__).resolve().parent
S=json.loads((HERE/'audit_statistics.json').read_text())
V=json.loads((HERE/'trace_audit_verified.json').read_text())
A=json.loads((HERE/'architecture_audit_verified.json').read_text())
CF=json.loads((HERE/'counterfactual_t5.json').read_text())
PROJECT=HERE.parents[1]
blocks=[]
def heading(t,l=1):blocks.append(('heading',t,l))
def para(t):blocks.append(('paragraph',t))
def table(headers,rows):blocks.append(('table',headers,rows))
def bullet(t):blocks.append(('bullet',t))
def quote(t,cite):blocks.append(('quote',t,cite))
def fmt(x):return f'{x:.2f}'
def ci(x):return f"[{fmt(x['ci_lo'])}, {fmt(x['ci_hi'])}]"
def tr(case,task,cfg='C3'):return next(r for r in V['worst10'] if r['case']==case and r['task']==task and r['pair'].startswith(cfg))
def ex(r,label,seq=None):return next(e for e in r['excerpts'] if e['label']==label and (seq is None or e['seq']==seq))
def citation(e):
    p=Path(e['file_path']).relative_to(PROJECT)
    return f'{p}, JSONL line {e["jsonl_line"]}, {e["actor"]}, {e["task"]}'
def snippet(e,needle,before=0,after=1):
    lines=e['verbatim'].splitlines();i=next(i for i,l in enumerate(lines) if needle in l)
    return '\n'.join(lines[max(0,i-before):i+after+1])
heading('Why the controller does not reliably improve this pipeline')
para('Read-only audit of the matched CrewAI batch. All scores use a 0–100 scale; differences use percentage points (pp).')
heading('Findings summary — observations versus hypotheses',2)
summary=('Data shows: The reported CrewAI means are correct. Each configuration has three case studies at seed 1, not three repeat runs of the same problem. '
'Every main paired 95% confidence interval includes zero. Homogeneous + controller minus heterogeneous is +0.66 pp consistency and −5.76 pp completeness. These results do not establish superiority or equivalence. '
'The nine audited largest task losses use a name-coverage proxy because the primary metrics exist only for final output. They represent three pipelines, not nine independent runs. '
'Traces confirm repeated unsupported complaints, unreviewed revisions, deletion of emitted content, and Student/Course examples entering unrelated domains. Two within-run T5 rescoring checks show local score reductions after revisions. '
'However, two heterogeneous pairs already differ at T1 before any controller action. Their full differences cannot be assigned to the controller. '
'The nearby Hermes runs have the same heterogeneous means and matching audited controller traffic. They do not show an opposite platform effect. '
'Hypotheses: Misaligned traceability demands cause unnecessary revisions; feedback based on partial artifacts produces unsafe changes; specialized workers may outperform the homogeneous workers. The traces support testing these mechanisms, but do not establish their average causal effects. '
'A uniform model team with a coordinator is not inherently strongest. This controller checks and requests revisions; it does not choose better task decompositions or guarantee correction.')
assert len(summary.split())<300
para(summary)
heading('A. Data check')
para('Source: controlleragent/results_crewai/. The 12 evaluation files reproduce all four configuration means. Offline scoring from the original T4/T5 artifacts matches every stored metric (12/12). Each configuration contains CS1 UCRAS, CS2 SHEMS and CS4 CKMS, all at seed 1. No CrewAI cell has a second evaluated run in this root.')
para('Scope correction: T1 models requirements/use cases; T2 specifies use cases; T3 produces a conceptual domain model; T4 combines sequence diagrams and design classes; T5 emits Java; T6 emits JUnit tests. Tasks use their immediate predecessor. Evidence: pipeline/maspipe/tasks.py:662–667, 815–823 and 952–959.')
para('Metric definitions: completeness is the fraction of ground-truth requirements whose required token groups occur in extracted production Java. Consistency averages ground-truth concept presence, operation presence and T4 design-class name presence in that Java. It omits the design component when no class declaration is extracted. Judge is null. Matching uses substrings or class-name text, not compiled behavior. Comments can therefore contribute evidence. Neither metric proves correctness or test adequacy. Evidence: pipeline/maspipe/evaluate.py:110–121, 162–184, 187–235; configs/c3_heterogeneous_controller.yaml:54.')
rows=[]
for cfg,label in [('C1','Homogeneous'),('C2','Heterogeneous'),('C3','Heterogeneous + controller'),('C4','Homogeneous + controller')]:
    x=S['statistics']['CrewAI'][cfg];a=x['consistency'];b=x['completeness']
    rows.append([cfg+' — '+label,str(a['n']),fmt(a['mean']),fmt(a['sd']),ci(a),fmt(b['mean']),fmt(b['sd']),ci(b)])
table(['Configuration','n','Consistency mean','SD','95% CI','Completeness mean','SD','95% CI'],rows)
para('Intervals use mean ± t(0.975, df=2) × sample SD / √3. They describe variation across these cases, not repeat-run generation noise. Case selection is fixed and normality cannot be checked at n=3; interpret intervals cautiously. Negative lower bounds (C1 completeness, C3 consistency) are unbounded t-interval artifacts, not possible negative scores.')
heading('Paired uncertainty',2)
rows=[]
for pair in ['C3-C2','C4-C1','C4-C2']:
    for m in ['consistency','completeness']:
        x=S['contrasts']['CrewAI'][pair][m];rows.append([pair,m,fmt(x['mean']),fmt(x['sd']),ci(x),str(x['signflip_p']),'Unresolved'])
table(['Comparison','Metric','Mean Δ','SD of Δ','95% paired CI','Exact sign-flip p','Conclusion'],rows)
para('Pairing uses the same case and seed. Every main contrast includes zero: do not rank configurations from these differences. Exact two-sided sign-flip tests agree; with three pairs their smallest attainable p-value is 0.25. This does not prove equal performance. Repeat-seed noise remains unmeasured. Sign-flip inference also assumes suitable symmetry/exchangeability; the study does not randomly assign these three cases.')
heading('Duplicates and copied-table checks',2)
para('The CrewAI summary CSV matches all 12 original evaluation files. Repeated discrete scores are genuine scorer outputs, not evidence of copied cells. Examples: C1/CS1 and C1/CS2 both have 57.41 consistency; three cells have 29.41 completeness. Full duplicate groups are stored in audit_statistics.json.')
para('Across platforms, 59/72 task artifacts are byte-identical and 10/12 metric pairs are identical. C2–C4 configuration means match exactly; C3/CS1 differs only at T1 among final artifacts. All nine audited task trajectories have identical model requests and responses in the corresponding Hermes controller runs. Shared evidence is not an independent replication. Hermes contains 13 evaluated folders: the full batch uses 12 latest cell runs and excludes an older same-seed C1/CS1 pilot. No older pilot is counted as an independent seed.')
heading('B. Paired task and phase comparison')
para('The evaluator has no primary per-task completeness/consistency series. Do not invent one. For localization only, this audit uses P = ½(concept-name coverage + operation-name coverage) in each full artifact. P is not requirement completeness, semantic consistency, correctness, or test coverage. Ground-truth names are used only for this offline analysis. The underlying coverage is rounded to four decimals, giving at most 0.01 pp rounding uncertainty in a difference.')
para('Below: with-controller minus without-controller for each task, matched case and seed. Each cell is a single observation; no task-specific generation-noise estimate exists. Changes are descriptive, not statistically established controller effects.')
rows=[]
for pair in ['C3-C2','C4-C1']:
    for case in ['cs1_ucras','cs2_shems','cs4_ckms']:
        rr=[next(x for x in S['task_pairs'] if (x['pair'],x['case'],x['task'])==(pair,case,t)) for t in ['T1','T2','T3','T4','T5','T6']]
        rows.append([pair,case.split('_')[1].upper(),*[f"{x['delta']:+.2f}" for x in rr]])
table(['Pair','Case','T1','T2','T3','T4','T5','T6'],rows)
para('Largest heterogeneous losses: SHEMS T5/T6 (−35.55 pp), CKMS T4 (−22.91), CKMS T5 (−16.66). Largest homogeneous losses: UCRAS T4/T6 (−11.80). Largest gains: homogeneous SHEMS T5 (+21.67), homogeneous CKMS T5 (+16.66), heterogeneous UCRAS T4/T5 (+11.80). Gains are also descriptive; some occur without a local revision.')
rows=[]
for task,phase in [('T1','Requirements'),('T2','Requirements'),('T3','Design'),('T4','Design'),('T5','Implementation'),('T6','Testing')]:
    rows.append([task,phase,*[f"{st.mean(x['delta'] for x in S['task_pairs'] if x['pair']==pair and x['task']==task):+.2f}" for pair in ['C3-C2','C4-C1']]])
table(['Task','Phase','Heterogeneous mean ΔP','Homogeneous mean ΔP'],rows)
para('C2/C3 UCRAS and SHEMS produce different T1 responses to identical model, messages and decoding options before controller action. The remaining four pairs share identical T1 traffic. Seed 1 and temperature zero do not make every response identical. This pre-intervention divergence confounds treatment attribution, even where the T1 coverage proxy is unchanged.')
heading('C. Largest task-pair losses: trace evidence')
para('Ranking uses ΔP across all 36 CrewAI task pairs. The nine largest losses with verified traces follow: seven belong to C3, two to C4; they cover only three distinct pipelines. The tenth-largest loss, C4 UCRAS T5 (−5.56 pp), has no local controller revision at T5 and was not trace-audited. Mode labels describe verified mechanisms or exposures, not percentages of the score loss caused by each mechanism. Full source paths, verbatim requests/responses and before/after artifacts appear in trace_audit_verified.json.')
case_order=[('cs2_shems','T5','C3'),('cs2_shems','T6','C3'),('cs4_ckms','T4','C3'),('cs4_ckms','T5','C3'),('cs1_ucras','T4','C4'),('cs1_ucras','T6','C4'),('cs4_ckms','T6','C3'),('cs2_shems','T4','C3'),('cs4_ckms','T3','C3')]
for rank,(case,task,cfg) in enumerate(case_order,1):
    r=tr(case,task,cfg);delta=next(x['delta'] for x in S['worst10'] if (x['case'],x['task'],x['pair'])==(case,task,r['pair']))
    heading(f"{rank}. {cfg} {case.split('_')[1].upper()} {task}: ΔP {delta:+.2f} pp",2)
    para(r['assessment'])
    if 'correction' in r:para(r['correction'])
    para('Confirmed labels: '+(', '.join(r['modes_confirmed']) or 'None')+'. Possible, not counted: '+(', '.join(r['modes_possible']) or 'None')+'.')
    if case=='cs2_shems' and task=='T5':
        e=ex(r,'actual_precontroller_first_valid_fallback');quote(snippet(e,'public class RealTimeData',after=4),citation(e))
        e=ex(r,'after_controller_selected_response');quote(snippet(e,'(and so on',after=2),citation(e))
    elif case=='cs2_shems' and task=='T6':
        e=ex(r,'after_controller_selected_response');quote(snippet(e,'realTimeData.getTemperature',before=1,after=2),citation(e))
        para('The selected T5 source defines no RealTimeData class or getTemperature method. T6 has no controller revision. The absent API is a worker invention; do not label it a local controller rewrite.')
    elif case=='cs4_ckms' and task=='T4':
        e=ex(r,'local_controller',17);quote(e['verbatim'].splitlines()[0],citation(e))
        e=ex(r,'before_controller_last_worker_artifact');quote(snippet(e,'-expirationStatus',before=1,after=2),citation(e))
    elif case=='cs4_ckms' and task=='T5':
        e=ex(r,'local_controller',31);quote(e['verbatim'].splitlines()[1],citation(e))
        e=ex(r,'immediate_predecessor_producer_controller_revision',20);quote(snippet(e,'+associate()',after=0),citation(e))
        e=ex(r,'after_controller_selected_response');quote(snippet(e,'associate(KeyRequest',after=1),citation(e))
    elif case=='cs1_ucras' and task=='T4':
        e=ex(r,'local_controller',17);quote(e['verbatim'],citation(e))
        para('The selected producer response at line 15 is the unchanged final T4 artifact. A worse pair score does not establish a harmful local override.')
    elif case=='cs1_ucras' and task=='T6':
        e=ex(r,'after_controller_selected_response');quote('\n'.join(e['verbatim'].splitlines()[:4]),citation(e))
        para('Before/after diff adds framing and a Java fence only. The test bodies do not change. The re-review gap exists, but this revision is not evidence of test degradation.')
    elif case=='cs4_ckms' and task=='T6':
        e=ex(r,'before_controller_last_worker_artifact');quote(snippet(e,'report.getKey().equals',after=0),citation(e))
        e=ex(r,'after_controller_selected_response');quote(snippet(e,'assertTrue(report.getKey() != null)',after=0),citation(e))
        para('A formatting complaint changes test semantics. No post-revision worker reviewer checks the weakened assertion. The revision still lacks the requested fences.')
    elif case=='cs2_shems' and task=='T4':
        e=ex(r,'local_controller',17);quote(e['verbatim'].splitlines()[0],citation(e))
        e=ex(r,'before_controller_last_worker_artifact');quote(snippet(e,'- generation:',after=2),citation(e))
        e=ex(r,'after_controller_selected_response');quote(snippet(e,'Enroll Student in Course',after=0),citation(e))
    else:
        e=ex(r,'local_controller',13);quote(e['verbatim'].splitlines()[0],citation(e))
        e=ex(r,'after_controller_selected_response');quote(snippet(e,'- Course:',after=2),citation(e))
        para('The first semantic reply is CONSISTENT, but missing UC identifiers triggers revision. The task prompt itself includes Student/Course examples. This supports a template-contamination mechanism, not proof that the examples alone caused the change.')
heading('D. Failure-mode counts and attribution limits')
para('Count unit: one audited configuration/case/task. Several modes can apply to one entry. Counts refer to the nine audited entries, not all controller interventions. A zero means not observed in this sample. M6 is not measurable from these traces; parameter count is not an ability test. C1/C2 have no controller and are comparison sources, not zero-failure conditions.')
rows=[]
for m,name in V['mode_definitions'].items():
    if m=='M6':vals=['Not established']*4
    else:vals=[str(V['counts_confirmed'][cfg][m]) for cfg in ['C3','C4','C3','C4']]
    rows.append([m+' — '+name,*vals])
table(['Verified mechanism/exposure','CrewAI C3 /7','CrewAI C4 /2','Hermes matched C3 /7','Hermes matched C4 /2'],rows)
para('Hermes columns examine the SAME matched tasks, not its independently selected worst cases. Requests and responses match in all three relevant controller trajectories. Do not add these columns together or treat them as independent replication. M2 counts emitted-content deletion, not proven harmful truncation. CKMS deletion includes off-domain classes whose removal may be desirable. M3 does not prove the earlier artifact was correct; SHEMS/CKMS T5 enter the controller as rejected fallbacks. M10 counts only explicit off-domain inheritance, not every task with a changed predecessor.')
heading('Local rescoring checks',2)
rows=[]
for case in ['cs2_shems','cs4_ckms']:
    a=next(x for x in CF if x['config']=='C3' and x['case']==case and x['variant']=='pre_T5_revision');b=next(x for x in CF if x['config']=='C3' and x['case']==case and x['variant']=='final')
    rows.append([case.split('_')[1].upper(),f"{a['consistency']*100:.2f} → {b['consistency']*100:.2f}",f"{a['completeness']*100:.2f} → {b['completeness']*100:.2f}",f"{a['main_classes']} → {b['main_classes']}"])
table(['Same C3 run, fixed final T4','Consistency before → after T5 revision','Completeness before → after','Extracted production files'],rows)
para('These offline substitutions isolate the stored T5 revision’s score change while holding T4 fixed. They are not new generation experiments or estimates of the full pipeline effect. SHEMS loses RealTimeData/Anomaly definitions; CKMS loses design-name matches. The whole C2–C3 difference also contains upstream changes, changed design denominators and pre-intervention response variation. No defensible percentage of the mean drop can be assigned to any one mode.')
para('The strongest explanation supported within these stored trajectories is revision-induced damage and prompt/domain drift, not bad task delegation. The mean heterogeneous drop remains a descriptive result with unresolved uncertainty. Uniform teams also need independent correctness checks: all C4 design-trace scores are 1.0, while only one C4 production build compiles. Name agreement does not guarantee working Java.')
heading('E. What the platforms actually implement')
table(['Component','CrewAI run implementation','Nearby Hermes implementation'],[
['Process','Python sequential T1–T6; single-agent/single-task Crew calls','Same application-level task chain; real AIAgent loop with one iteration'],
['Controller authority','Detect contradictions; ask task producer to revise; no dynamic decomposition','Same control policy'],
['Delegation','Python run_single_task; not a native hierarchical manager','Same explicit dispatch; no delegation tool'],
['Memory/context','Python artifacts ledger; prompts include immediate predecessor','Same ledger; tools, memory, persistence and compression disabled'],
['Semantic view','Predecessor clipped to 6000 characters; candidate to 8000','Same clipping'],
['Revision safety','Candidate clipped to 8000; structural validation only; no worker re-review','Same gap; last revision not followed by another consistency check'],
['Handoff','C3/C4 also add deterministic orchestrator; fail_fast=false advances nonempty failures','Same bundle'],
['Prompt transport','Native adapter sends aligned role/goal/backstory plus task/expected output','Matching native model messages/options']])
para('Evidence: maspipe/pipeline.py:153–163, 378–410, 423–449; controller.py:216–227, 269–311; orchestrator.py:151–200, 216–229, 242–300; native_llm.py:36–41, 67–91; hermespipe/runtime.py:125–156. Paths are relative to each platform’s pipeline directory. Verified source excerpts are retained in architecture_audit_verified.json. Current source establishes implementation; stored calls establish actual historical traffic. Do not infer historical reviewer-parser behavior solely from current code.')
para('Model assignments: C1/C4 workers use llama3:8b; C4 controller also uses llama3:8b. C2/C3 use granite3.3:8b (T1/T2), mistral:7b (T3/T4), deepseek-coder:6.7b (T5), and qwen2.5-coder:7b-instruct-q4_K_M (T6). C3 controller uses gemma2:9b-instruct-q6_K. Each producer/reviewer pair shares its task model. Manifests and recorded model names confirm these assignments; C4’s opening Gemma comment is stale.')
para('The nearby Hermes C2/C3 means and their drop equal CrewAI exactly. No implementation difference in these data explains an opposite heterogeneous effect because that effect is absent. CrewAI/Hermes are aligned implementations, not two independent treatments of hierarchy or shared memory. A comparison with another platform needs that platform’s actual logs.')
para('Additional implementation risks, not assigned causal counts: the controller treats blank/unrecognized semantic replies as no findings. A lowercase inconsistent: parser probe raises IndexError because selection and splitting use different case handling. These offline probes show defects, not evidence that they caused the audited losses. Controller settings also add both semantic checks and deterministic handoffs, so C3–C2/C4–C1 are bundled treatments. Average model-call counts rise from 20 to 38.33 for heterogeneous and 12 to 24.33 for homogeneous.')
heading('F. Top three hypotheses and controlled tests')
heading('1. Contract mismatch drives unnecessary revision and domain contamination',2)
para('Evidence: T3 semantic CONSISTENT still triggers UC-label complaints; the revised CKMS domain model introduces Course/Student. Shared prompts contain those examples. Test a versioned 2×2 ablation: current versus aligned ID contract, crossed with case-specific versus neutral examples. Hold models, predecessor artifacts, seed, decoding and revision cap fixed. Do not change both factors in one undiagnosable comparison. Prediction: fewer unnecessary revisions and fewer foreign classes, without lower final completeness. Reject this explanation if these outcomes do not improve with adequate paired replication.')
heading('2. Revision authority is unsafe without full evidence and re-review',2)
para('Evidence: fixed 6000/8000-character clips, no worker re-review, false absence complaints about visible fields, and two T5 local score reductions. Use a versioned factorial test: clipped versus full artifacts crossed with current revisions versus re-reviewed revisions. Keep the controller model and workers fixed. Include a review-only baseline that cannot change artifacts. Use an explicit token policy; do not silently clip when full input exceeds the window. Prediction: re-review prevents harmful local edits; full artifacts help only where omissions matter. Measure candidate-to-final score changes, compilation and fixed acceptance outcomes. Reject truncation as the cause if full context alone does not help.')
heading('3. Phase specialization and controller-model interactions—not uniformity—govern the outcome',2)
para('Evidence: C4 versus C2 changes worker families, while C3 versus C4 changes both workers and controller model. Traces cannot show that Gemma is intrinsically weaker. Branch identical pre-controller artifacts into no controller, Gemma controller and Llama controller, for both worker sets. Hold controller prompts, decoding and revision budgets fixed; block by case/seed and randomize execution order. Replay shared pre-controller candidates to remove the observed T1 divergence. Prediction: an interaction between worker set and controller model, or disappearance of the aggregate difference after pairing is fixed. Reject a controller-ability claim if the model contrast is not resolved by paired intervals and fixed acceptance results.')
para('For all tests: create a new protocol/version; preserve these runs. Predefine a smallest meaningful improvement and a sample-size plan from pilot variance. Use repeated seeds per case, analyze paired changes within case, and do not count T1–T6 or platform duplicates as independent runs. Report uncertainty separately for stochastic repeats and case generalization. Blindly score final Java/tests with fixed acceptance checks as well as the original name-based metrics. Report cost and failure rate. Do not tune evaluation thresholds after inspecting treatment results.')
heading('Reproducibility and delivered evidence')
para('Original result files were read-only. No models were called and no new pipeline runs were started. Metric recomputation verifies 12/12 CrewAI scores; source verification checks 169 verbatim trace excerpts, 33 executable-source excerpts and 240 unchanged result-file hashes. The report corrects a first-valid fallback misidentification in SHEMS T5 and removes heuristic propagation/hallucination labels that the original counting script could not substantiate.')
para('Audit directory: '+str(HERE)+'. Files: recompute.py; statistics_audit.py; verify_evidence.py; audit_statistics.json; primary_scores.csv; task_pairs.csv; metric_validation.json; source_hashes.json; counterfactual_t5.json; trace_audit_verified.json; architecture_audit_verified.json. Reproduce with the isolated CrewAI interpreter for recompute.py, then system Python with scipy for statistics_audit.py. The full report is Controller_Findings.docx and REPORT.md.')
# Write markdown and Word from the same verified content.
md=[]
doc=Document();sec=doc.sections[0];sec.top_margin=Inches(.65);sec.bottom_margin=Inches(.65);sec.left_margin=Inches(.65);sec.right_margin=Inches(.65)
doc.styles['Normal'].font.name='Calibri';doc.styles['Normal'].font.size=Pt(10)
doc.styles['Normal'].paragraph_format.space_after=Pt(6)
for b in blocks:
    if b[0]=='heading':md.append('#'*b[2]+' '+b[1]);doc.add_heading(b[1],b[2])
    elif b[0] in ['paragraph','bullet']:
        md.append(('- ' if b[0]=='bullet' else '')+b[1]);doc.add_paragraph(b[1],style='List Bullet' if b[0]=='bullet' else None)
    elif b[0]=='quote':
        md.append('```text\n'+b[1]+'\n```\nSource: '+b[2]);p=doc.add_paragraph();r=p.add_run(b[1]);r.font.name='Consolas';r.font.size=Pt(8);p.paragraph_format.left_indent=Inches(.15);p=doc.add_paragraph('Source: '+b[2]);p.runs[0].font.size=Pt(8)
    elif b[0]=='table':
        h,rows=b[1],b[2];md.append('| '+' | '.join(h)+' |\n| '+' | '.join(['---']*len(h))+' |\n'+'\n'.join('| '+' | '.join(map(str,row))+' |' for row in rows))
        tb=doc.add_table(rows=1,cols=len(h));tb.style='Table Grid'
        for c,t in zip(tb.rows[0].cells,h):c.text=t
        for row in rows:
            for c,t in zip(tb.add_row().cells,row):c.text=str(t)
        for i,row in enumerate(tb.rows):
            for cell in row.cells:
                for p in cell.paragraphs:
                    for run in p.runs:run.font.size=Pt(8);run.bold=i==0
    md.append('')
(HERE/'REPORT.md').write_text('\n'.join(md))
doc.save(HERE/'Controller_Findings.docx')
# Read the real written document; verify every heading, table cell and quote survived.
loaded=Document(HERE/'Controller_Findings.docx')
assert len(loaded.tables)==sum(b[0]=='table' for b in blocks)
body='\n'.join(p.text for p in loaded.paragraphs)
for b in blocks:
    if b[0] in ['heading','paragraph','bullet','quote']:assert b[1] in body
assert all(len(tb.rows)==len(b[2])+1 for tb,b in zip(loaded.tables,[b for b in blocks if b[0]=='table']))
with zipfile.ZipFile(HERE/'Controller_Findings.docx') as z:assert z.testzip() is None
print('Report verified:',len(summary.split()),'summary words;',len(loaded.tables),'tables;',len(loaded.paragraphs),'body paragraphs')
print('DOCX',str(HERE/'Controller_Findings.docx'))
