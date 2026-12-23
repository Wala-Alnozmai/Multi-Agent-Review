"""Isolated runner and content-based completion validation for OpenClow runs."""
from __future__ import annotations
import pathlib
import json
import hashlib
import dataclasses

def sha256(data):
    return hashlib.sha256(data.encode() if isinstance(data, str) else data).hexdigest()

def protocol_snapshot(config, case):
    paths = list((ROOT / 'pipeline/OpenClawpipe').glob('*.py'))
    paths += list((ROOT / 'pipeline/configs').glob('*.yaml'))
    paths += [ROOT/'case_studies'/key/name for key in CASES for name in ('system_description.md','ground_truth.yaml')]
    paths += [ROOT/name for name in ('OpenClaw_experiment.py','run_OpenClaw.sh','run_all_experiments.sh','OpenClaw_source.json','requirements-OpenClow.lock.txt')]
    paths += [ROOT/'.OpenClow-source/run_agent.py']
    paths += list((ROOT/'.OpenClow-source/agent').rglob('*.py'))
    paths += sorted((ROOT / 'pipeline/acceptance').rglob('*.java'))
    payload = {
        'OpenClaw_commit': OpenClaw_COMMIT,
        'config': dataclasses.asdict(config),
        'case': {'key': case.key, 'system_description': case.system_description, 'ground_truth': case.ground_truth},
        'files': {str(p.relative_to(ROOT)): sha256(p.read_bytes()) for p in sorted(paths)},
    }
    payload['fingerprint'] = sha256(json.dumps(payload, sort_keys=True, default=str))
    return payload
import urllib.request
import argparse
import sys
import datetime as dt
import signal
import traceback
import subprocess
import os
import platform


def environment_metadata(preflight_result):
    """Retain original environment fields without Ollama CLI/default-port access."""
    def version(command):
        try:
            result = subprocess.run(command, capture_output=True, text=True, timeout=30)
            return (result.stdout or result.stderr).strip() or 'unavailable'
        except (OSError, subprocess.SubprocessError):
            return 'unavailable'
    return {
        'timestamp': dt.datetime.now().astimezone().isoformat(),
        'python': sys.version,
        'platform': platform.platform(),
        'machine': platform.machine(),
        'java': version(['java', '--version']),
        'maven': version(['mvn', '-v']).splitlines()[0],
        'ollama_models': preflight_result['available_models'],
    }


def verify_OpenClaw_source():
    source=pathlib.Path(os.environ.get('OpenClaw_SOURCE',ROOT/'.OpenClow-source')).resolve()
    if source != (ROOT/'.OpenClow-source').resolve():
        raise ValueError('Only the experiment-owned pinned OpenClow source is permitted')
    provenance=json.loads((ROOT/'OpenClaw_source.json').read_text())
    commit=provenance['commit']
    if commit != OpenClaw_COMMIT or provenance['source_dir'] != '.OpenClow-source':
        raise ValueError(f'OpenClow archive provenance mismatch: {commit}')
    if not (source/'run_agent.py').is_file():
        raise ValueError('Pinned OpenClow archive lacks run_agent.py')
    return commit


def run_one(config_name, case_key, *, results_root=None, seed=1):
    if config_name not in CONFIGS or case_key not in CASES or seed != 1:
        raise ValueError('Use one canonical C1-C4 / CS1-CS4 condition with seed 1')
    from OpenClawpipe.config import load_config, load_case_study
    from OpenClawpipe.pipeline import Pipeline
    from OpenClawpipe.tasks import SIX_STEP_TASKS
    from OpenClawpipe.javabuild import build_and_test, write_report
    from OpenClawpipe.evaluate import evaluate_run
    config=load_config(config_name); case=load_case_study(case_key)
    output=safe_results_root(results_root)
    stamp=dt.datetime.now().strftime('%Y%m%d-%H%M%S-%f')
    run_dir=output/config.name/case.key/f'seed1-{stamp}'
    run_dir.mkdir(parents=True,exist_ok=False)
    manifest={'config_name':config.name,'config':config.raw,'config_fingerprint':config.fingerprint(),'case_study':case.key,'seed':1,'status':'running','protocol':protocol_snapshot(config,case),'started_at':dt.datetime.now().astimezone().isoformat()}
    manifest_path=run_dir/'manifest.json'
    manifest_path.write_text(json.dumps(manifest,indent=2,default=str))
    controller=None
    exit_code=1
    old_handler=signal.getsignal(signal.SIGTERM)
    def interrupt(signum,frame):
        raise KeyboardInterrupt('SIGTERM')
    signal.signal(signal.SIGTERM,interrupt)
    with (run_dir/'run.log').open('w') as file:
        def log(message):
            print(message,flush=True); file.write(message+'\n'); file.flush()
        log(f'output: {run_dir}')
        log(f'protocol: {manifest["protocol"]["fingerprint"]}')
        try:
            manifest['OpenClaw_commit_verified']=verify_OpenClaw_source()
            manifest['preflight']=preflight([load_config(c) for c in CONFIGS])
            manifest['environment']=environment_metadata(manifest['preflight'])
            if config.controller is not None:
                from OpenClawpipe.controller import Controller
                controller=Controller(config.controller,case,1,config.controller_policy,log=log,tasks_map=SIX_STEP_TASKS)
            pipeline=Pipeline(config,case,1,run_dir,log=log,controller=controller)
            try:
                pipeline.run()
            finally:
                if controller is not None:
                    controller.write_ledger(run_dir/'controller_ledger.json')
            acceptance=ROOT/'pipeline/acceptance'/case.key
            acceptance=acceptance if acceptance.is_dir() and any(acceptance.glob('*.java')) else None
            build=build_and_test(pipeline.artifacts.get('T5',''),pipeline.artifacts.get('T6',''),case.ground_truth.get('java_package','app'),run_dir/'java',acceptance_dir=acceptance)
            write_report(build,run_dir/'build.json')
            log(f'measured compile_ok={build.compile_ok}; generated tests_failed={build.tests_failed}; tests_errors={build.tests_errors}')
            evaluate_run(run_dir,config,case,1,build,use_judge=False)
            result=validate_run(run_dir,allow_running=True)
            for warning in result['warnings']: log('WARNING: '+warning)
            if not result['complete']:
                raise RuntimeError('completion validation failed: '+ '; '.join(result['errors']))
            manifest['status']='complete'; exit_code=0
            log('complete: six-task execution and evaluation verified (quality outcomes are not completion gates)')
        except KeyboardInterrupt:
            manifest['status']='interrupted'; exit_code=130
            log('interrupted: partial artifacts retained; no task-level resume/adoption')
        except Exception as exc:
            manifest['status']='failed'; manifest['error']=f'{type(exc).__name__}: {exc}'
            log(manifest['error']); log(traceback.format_exc())
        finally:
            manifest['finished_at']=dt.datetime.now().astimezone().isoformat()
            manifest_path.write_text(json.dumps(manifest,indent=2,default=str))
            signal.signal(signal.SIGTERM,old_handler)
    seal_run(run_dir)
    if exit_code==0:
        result=validate_run(run_dir)
        if not result['complete']:
            manifest['status']='failed'; manifest['error']='post-seal validation failed: '+ '; '.join(result['errors'])
            manifest_path.write_text(json.dumps(manifest,indent=2,default=str))
            with (run_dir/'run.log').open('a') as file: file.write(manifest['error']+'\n')
            seal_run(run_dir)
            return 1
    return exit_code

CONFIGS = ('c1_homogeneous', 'c2_heterogeneous', 'c3_heterogeneous_controller', 'c4_homogeneous_controller')
CASES = ('cs1_ucras', 'cs2_shems', 'cs4_ckms')

def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest='command',required=True)
    sub.add_parser('preflight',help='Read only exact model tags from the pinned endpoint')
    p=sub.add_parser('run',help='One fresh six-task run; never starts a batch')
    p.add_argument('--config',choices=CONFIGS,required=True)
    p.add_argument('--case',choices=CASES,required=True)
    p.add_argument('--seed',type=int,choices=[1],default=1)
    p.add_argument('--results-root')
    p=sub.add_parser('validate',help='Read-only offline content and hash validation')
    p.add_argument('--run',required=True)
    p=sub.add_parser('batch',help='Sequential C1-C4 × CS1-CS4; failures restart fresh on resume, never splice tasks')
    p.add_argument('--dry-run',action='store_true')
    p.add_argument('--resume',action='store_true')
    p.add_argument('--results-root')
    args=parser.parse_args(argv)
    try:
        if args.command=='preflight':
            from OpenClawpipe.config import load_config
            print(json.dumps(preflight([load_config(c) for c in CONFIGS]),indent=2)); return 0
        if args.command=='run':
            return run_one(args.config,args.case,results_root=args.results_root,seed=args.seed)
        if args.command=='validate':
            result=validate_run(args.run)
            print(json.dumps(result,indent=2)); return 0 if result['complete'] else 1
        output=safe_results_root(args.results_root)
        for cfg in CONFIGS:
            for case in CASES:
                if args.dry_run:
                    print(f'{cfg} {case} seed=1'); continue
                skip=False
                if args.resume:
                    for candidate in sorted((output/cfg/case).glob('seed1-*'),reverse=True):
                        result=validate_run(candidate)
                        if result['complete']:
                            manifest=json.loads((candidate/'manifest.json').read_text())
                            if (manifest['config_name'],manifest['case_study'],manifest['seed'])==(cfg,case,1):
                                print(f'SKIP validated complete cell: {candidate}'); skip=True; break
                if not skip:
                    code=run_one(cfg,case,results_root=str(output),seed=1)
                    if code: return code
        return 0
    except (OSError,ValueError,KeyError) as exc:
        print(f'{type(exc).__name__}: {exc}',file=sys.stderr); return 2

ENDPOINT = 'http://127.0.0.1:11439'
OpenClaw_COMMIT = '439334127f012e1ee0685acd5dba288e459af0ec'

def preflight(configs):
    specs = []
    for config in configs:
        specs.extend(config.models.values())
        specs.extend(s for s in (config.controller, config.judge) if s is not None)
    if any(s.base_url != ENDPOINT or s.provider != 'ollama' for s in specs):
        raise ValueError('Only the pinned Ollama endpoint is permitted')
    required = sorted({s.model for s in specs})
    with urllib.request.urlopen(ENDPOINT + '/api/tags', timeout=30) as response:
        data = json.load(response)
    available = {m['name'] for m in data['models']}
    missing = sorted(set(required) - available)
    if missing:
        raise ValueError(f'missing exact model tags: {missing}')
    return {'endpoint': ENDPOINT, 'required_models': required, 'available_models': sorted(available)}

ROOT = pathlib.Path(__file__).resolve().parent
RESULTS_ROOT = ROOT / 'results_OpenClaw'

def run_hashes(run_dir):
    hashes={}
    for path in sorted(run_dir.rglob('*')):
        if path.is_symlink():
            raise ValueError(f'run files must not be symlinks: {path}')
        if path.is_file() and path.name != 'audit_hashes.json':
            hashes[str(path.relative_to(run_dir))]=sha256(path.read_bytes())
    return hashes

def seal_run(run_dir):
    run_dir=safe_results_root(str(run_dir))
    (run_dir/'audit_hashes.json').write_text(json.dumps(run_hashes(run_dir),indent=2,sort_keys=True))


def validate_run(run_dir, *, allow_running=False):
    run_dir = safe_results_root(str(run_dir))
    errors, warnings = [], []
    try:
        manifest = json.loads((run_dir / 'manifest.json').read_text())
        for field in ('config_name', 'case_study', 'seed', 'protocol', 'status'):
            if field not in manifest:
                errors.append(f'manifest missing {field}')
        for name in ('trace.json', 'model_calls.jsonl', 'artifact_flow.json', 'build.json', 'evaluation.json', 'run.log'):
            path = run_dir / name
            if not path.is_file() or not path.stat().st_size:
                errors.append(f'missing or empty {name}')
        if not errors:
            from OpenClawpipe.tasks import SIX_STEP_ORDER, SIX_STEP_TASKS
            from OpenClawpipe.config import load_config, load_case_study
            cfg = load_config(manifest['config_name'])
            case = load_case_study(manifest['case_study'])
            current_protocol = protocol_snapshot(cfg, case)
            recorded_protocol = manifest['protocol']
            if recorded_protocol != current_protocol:
                # An explicitly recorded, non-generative cleanup may retire notes
                # without rewriting sealed run evidence or accepting other changes.
                migration_path = ROOT / 'verification_OpenClaw/source_cleanup_hashes.json'
                normalized = json.loads(json.dumps(recorded_protocol))
                if migration_path.is_file():
                    for name, pair in json.loads(migration_path.read_text()).items():
                        if (normalized['files'].get(name) == pair['before']
                                and current_protocol['files'].get(name) == pair['after']):
                            normalized['files'][name] = pair['after']
                normalized.pop('fingerprint', None)
                normalized['fingerprint'] = sha256(json.dumps(normalized, sort_keys=True, default=str))
                if normalized != current_protocol:
                    errors.append('full protocol fingerprint/content mismatch')
            if manifest.get('config') != cfg.raw or manifest['seed'] != 1:
                errors.append('manifest config or fixed seed mismatch')
            trace = json.loads((run_dir / 'trace.json').read_text())
            if [t['task_id'] for t in trace['tasks']] != SIX_STEP_ORDER:
                errors.append('trace task order is not the six-step protocol')
            for field, expected in {'config':cfg.name,'case_study':case.key,'seed':1,'config_fingerprint':cfg.fingerprint(),'max_iterations':cfg.max_iterations,'max_retries':cfg.max_retries}.items():
                if trace.get(field) != expected:
                    errors.append(f'trace {field} mismatch')
            artifacts = {}
            for tid in SIX_STEP_ORDER:
                spec = SIX_STEP_TASKS[tid]
                artifacts[tid] = (run_dir / 'artifacts' / spec.artifact_filename).read_text()
                if not artifacts[tid].strip() or not spec.validator(artifacts[tid]):
                    errors.append(f'{tid} empty or structurally invalid artifact')
            for task in trace['tasks']:
                tid=task['task_id']
                if task['model'] != cfg.model_for(tid).litellm_model:
                    errors.append(f'{tid} trace model mismatch')
                if task.get('artifact') is not None and task['artifact'] != artifacts[tid]:
                    errors.append(f'{tid} trace artifact mismatch')
                if not task.get('attempts') or not task.get('reviews'):
                    errors.append(f'{tid} missing attempts/reviews')
                if any(a.get('error') for a in task.get('attempts',[])):
                    errors.append(f'{tid} API attempt failure')
                if task.get('fallback_used') or not task.get('approved'):
                    warnings.append(f'{tid}: fallback/rejected artifact retained by original protocol')
            flow=json.loads((run_dir/'artifact_flow.json').read_text())['tasks']
            expected_flow=[{'task_id':t,'upstream':{dep:sha256(artifacts[dep]) for dep in SIX_STEP_TASKS[t].upstream},'artifact_sha256':sha256(artifacts[t])} for t in SIX_STEP_ORDER]
            if flow != expected_flow:
                errors.append('artifact flow upstream/final hash mismatch')
            calls=[json.loads(line) for line in (run_dir/'model_calls.jsonl').read_text().splitlines() if line.strip()]
            for call in calls:
                tid=call['task_id']; phase=call['phase']
                if phase not in ('producer','reviewer','controller') or call['actor'] != phase:
                    errors.append(f'{tid}: unknown/mismatched actual actor')
                if call['prompt'] != call['description']:
                    errors.append(f'{tid}: raw prompt/description mismatch')
                spec=cfg.controller if phase=='controller' else cfg.model_for(tid)
                if spec is not None:
                    for key,value in {'seed':1,'temperature':spec.temperature,'top_p':spec.top_p,'num_ctx':spec.num_ctx,'max_tokens':spec.max_tokens}.items():
                        if call[key] != value:
                            errors.append(f'{tid}/{phase}: raw audit {key} mismatch')
                if phase in ('producer','reviewer'):
                    task_spec=SIX_STEP_TASKS[tid]
                    persona=f'{getattr(task_spec,phase+"_role")}\nGoal: {getattr(task_spec,phase+"_goal")}\nBackstory: {getattr(task_spec,phase+"_backstory")}'
                    expected_output=task_spec.expected_output if phase=='producer' else "Either 'APPROVED' or 'REJECTED: [specific feedback]'"
                    if call['system_prompt'] != persona or call['expected_output'] != expected_output:
                        errors.append(f'{tid}/{phase}: original persona/expected output changed')
                    if phase=='producer':
                        instructions=task_spec.instructions.format(system_description=case.system_description.strip(),java_package=case.ground_truth.get('java_package','app'))
                        if not call['description'].startswith(instructions+'\n\n'):
                            errors.append(f'{tid}: original task instructions changed')
                if spec is None:
                    errors.append('unexpected controller call'); continue
                settings={'temperature':spec.temperature,'top_p':spec.top_p,'seed':1}
                if spec.num_ctx is not None: settings['num_ctx']=spec.num_ctx
                if spec.max_tokens is not None: settings['num_predict']=spec.max_tokens
                if call['model'] != spec.model or call['base_url'] != ENDPOINT or call['settings'] != settings:
                    errors.append(f'{tid}/{phase}: exact model/decoding/endpoint mismatch')
                if call['error'] or not call['raw_response'].strip():
                    errors.append(f'{tid}/{phase}: failed or empty actual API call')
                for field in ('description','system_prompt','expected_output','tokens'):
                    if field not in call:
                        errors.append(f'{tid}/{phase}: missing raw audit {field}')
            for tid in SIX_STEP_ORDER:
                for phase in ('producer','reviewer'):
                    if not any(c['task_id']==tid and c['phase']==phase for c in calls):
                        errors.append(f'{tid}: missing actual {phase} call')
                for c in calls:
                    if c['task_id']==tid and c['phase']=='producer':
                        for dep in SIX_STEP_TASKS[tid].upstream:
                            if artifacts[dep] not in c['description']:
                                errors.append(f'{tid}: full upstream {dep} not passed to producer')
            from OpenClawpipe.validators import strip_thought_block
            from OpenClawpipe.tasks import review_prompt
            from OpenClawpipe.verdicts import reviewer_approved
            for tid in SIX_STEP_ORDER:
                producer_calls=[c for c in calls if c['task_id']==tid and c['phase']=='producer']
                reviewer_calls=[c for c in calls if c['task_id']==tid and c['phase']=='reviewer']
                task=next(t for t in trace['tasks'] if t['task_id']==tid)
                if artifacts[tid] not in [strip_thought_block(c['raw_response']) for c in producer_calls]:
                    errors.append(f'{tid}: final artifact lacks actual producer provenance')
                if len(reviewer_calls)!=len(task['reviews']):
                    errors.append(f'{tid}: actual reviewer count differs from trace')
                candidates=[strip_thought_block(c['raw_response']) for c in producer_calls]
                for c,review in zip(reviewer_calls,task['reviews']):
                    if c['description'] not in [review_prompt(SIX_STEP_TASKS[tid],text) for text in candidates]:
                        errors.append(f'{tid}: reviewer rubric/candidate does not match actual producer output')
                    if strip_thought_block(c['raw_response'])[:2000] != review['verdict'] or reviewer_approved(c['raw_response']) != review['approved']:
                        errors.append(f'{tid}: actual reviewer verdict differs from trace')
            controller_path=run_dir/'controller_ledger.json'
            report_path=run_dir/'orchestrator_report.json'
            if cfg.controller is None:
                if controller_path.exists() or report_path.exists() or any(c['phase']=='controller' for c in calls):
                    errors.append('controller must be absent for C1/C2')
            else:
                for p in (controller_path,report_path):
                    if not p.is_file() or not json.loads(p.read_text()):
                        errors.append(f'missing/empty {p.name}')
                ledger=json.loads(controller_path.read_text())
                report=json.loads(report_path.read_text())
                entries=ledger['interventions']
                if ledger['controller_model'] != cfg.controller.litellm_model or ledger['max_consistency_rounds'] != cfg.controller_policy.get('max_consistency_rounds',2) or ledger['checks'] != sorted(cfg.controller_policy.get('checks',[])):
                    errors.append('controller ledger model/policy mismatch')
                if {e['task_id'] for e in entries} != set(SIX_STEP_ORDER):
                    errors.append('controller ledger lacks all six task gates')
                summary={'tasks_gated':len({e['task_id'] for e in entries}),'tasks_passed_first_check':len({e['task_id'] for e in entries if e['passed'] and e['round_index']==1}),'revisions_forced':sum(1 for e in entries if e['revised']),'total_findings':sum(len(e['findings']) for e in entries)}
                if ledger['summary'] != summary:
                    errors.append('controller ledger summary mismatch')
                for tid in SIX_STEP_ORDER:
                    if SIX_STEP_TASKS[tid].upstream and not any(c['phase']=='controller' and c['task_id']==tid for c in calls):
                        errors.append(f'{tid}: missing actual cross-phase controller check')
                expected_policy={'max_revision_rounds':cfg.orchestrator_policy.get('max_revision_rounds',2),'enforce_contracts':cfg.orchestrator_policy.get('enforce_handoff_contracts',True),'fail_fast':cfg.orchestrator_policy.get('fail_fast',False)}
                if report['orchestrator_model'] != cfg.controller.litellm_model or report['policy'] != expected_policy:
                    errors.append('orchestrator model/policy mismatch')
                validations=report['validations']
                if [v['task_id'] for v in validations] != SIX_STEP_ORDER:
                    errors.append('orchestrator validations lack full task order')
                expected_summary={'total_phases':len(SIX_STEP_ORDER),'successful':sum(v['status']!='failed' for v in validations),'failed':sum(v['status']=='failed' for v in validations),'total_violations':sum(len(v['violations']) for v in validations),'total_revisions':sum(v['revisions_attempted'] for v in validations)}
                if report['summary'] != expected_summary:
                    errors.append('orchestrator summary mismatch')
                if expected_summary['failed'] or summary['total_findings']:
                    warnings.append('original fail_fast=false handoff/controller findings retained as measured outcomes')
            ev=json.loads((run_dir/'evaluation.json').read_text())
            import math
            for metric in ('completeness','consistency'):
                value=ev[metric]
                if isinstance(value,bool) or not isinstance(value,(int,float)) or not math.isfinite(value) or not 0<=value<=1:
                    errors.append(f'evaluation {metric} is not a finite numeric proportion')
            build=json.loads((run_dir/'build.json').read_text())
            from OpenClawpipe.evaluate import _final_code, evaluate_completeness, evaluate_consistency, baseline_task_validity
            from OpenClawpipe.javabuild import BuildReport
            BuildReport(**build)
            code=_final_code(artifacts,case.ground_truth.get('java_package','app'),'T5')
            comp,items=evaluate_completeness(case,code,None)
            cons,detail=evaluate_consistency(case,artifacts,code)
            expected={'config':cfg.name,'case_study':case.key,'seed':1,'completeness':round(comp,4),'consistency':round(cons,4),'completeness_items':[dataclasses.asdict(i) for i in items],'consistency_detail':detail,'task_validity':baseline_task_validity(trace),'build':build}
            if ev != expected:
                errors.append('evaluation differs from independently recomputed predicates/build')
        if manifest.get('status') != 'complete' and not (allow_running and manifest.get('status') == 'running'):
            errors.append('run status is not complete')
        if not allow_running:
            sealed=json.loads((run_dir/'audit_hashes.json').read_text())
            if sealed != run_hashes(run_dir):
                errors.append('final audit/artifact hash set mismatch')
    except (OSError, ValueError, TypeError, KeyError, AttributeError, ImportError, StopIteration, IndexError) as exc:
        errors.append(f'{type(exc).__name__}: {exc}')
    return {'complete': not errors, 'errors': errors, 'warnings': warnings, 'run_dir': str(run_dir)}


def safe_results_root(value: str | None) -> pathlib.Path:
    path = pathlib.Path(value).resolve() if value else RESULTS_ROOT.resolve()
    if not path.is_relative_to(RESULTS_ROOT.resolve()):
        raise ValueError('OpenClow outputs must stay inside this experiment\'s results_OpenClaw/')
    return path


if __name__ == '__main__':
    sys.path.insert(0, str(ROOT / 'pipeline'))
    raise SystemExit(main())
