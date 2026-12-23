"""Read-only audit. Run with controlleragent/.venv-crewai/bin/python -I.
Reads frozen artifacts and recomputes primary metrics without model calls.
Writes only analysis_controller_audit/. No inference or build is executed.
"""
from pathlib import Path
import sys, json, csv, hashlib
ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'analysis_controller_effect'))
import analyze as A
A.OUT = OUT
A.main()
# The reused helper's platform summary omits Hermes' nested response field.
# Discard that obsolete summary; statistics_audit.py builds a field-normalized audit.
(OUT / 'summary.json').unlink()
checks = []
for cfg in A.CONFIGS:
    for casekey in A.CASES:
        rd = A.run_dir(A.RES, cfg, casekey)
        case = A.load_case_study(casekey)
        arts = {t: (rd/'artifacts'/A.SIX_STEP_TASKS[t].artifact_filename).read_text() for t in A.SIX_STEP_ORDER}
        code = A.code_of(arts['T5'], case.ground_truth.get('java_package','app'))
        comp, _ = A.evaluate_completeness(case, code, None)
        cons, _ = A.evaluate_consistency(case, arts, code)
        stored = json.loads((rd/'evaluation.json').read_text())
        checks.append({'config': A.SHORT[cfg], 'case': casekey, 'path':str(rd),
                       'stored': [stored['consistency'],stored['completeness']],
                       'recomputed': [round(cons,4),round(comp,4)],
                       'match': [stored['consistency'],stored['completeness']] == [round(cons,4),round(comp,4)]})
assert len(checks)==len(A.CONFIGS)*len(A.CASES) and all(x['match'] for x in checks)
(OUT/'metric_validation.json').write_text(json.dumps(checks,indent=2))
print(f'Primary metrics recomputed from artifacts: {len(checks)}/{len(checks)} match stored values')
