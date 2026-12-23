"""Runner safety and resume contracts, independent of inference."""
from __future__ import annotations
import importlib.util
import pathlib
import sys
import pytest

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

def runner():
    if importlib.util.find_spec('OpenClaw_experiment') is None:
        pytest.fail('OpenClow runner does not implement output isolation yet')
    import OpenClaw_experiment
    return OpenClaw_experiment

def test_preserved_environment_metadata_does_not_probe_default_ollama(monkeypatch):
    r = runner()
    assert hasattr(r, 'environment_metadata'), 'original environment metadata fields must be retained'
    commands = []
    from types import SimpleNamespace
    def run(cmd, **kwargs):
        commands.append(cmd)
        return SimpleNamespace(stdout='actual tool version\nmore', stderr='', returncode=0)
    monkeypatch.setattr(r.platform, 'platform', lambda: 'offline platform fixture')
    monkeypatch.setattr(r.subprocess, 'run', run)
    meta = r.environment_metadata({'available_models': ['llama3:8b']})
    assert set(meta) == {'timestamp', 'python', 'platform', 'machine', 'java', 'maven', 'ollama_models'}
    assert meta['ollama_models'] == ['llama3:8b']
    assert all(meta.values())
    assert commands == [['java', '--version'], ['mvn', '-v']]


def test_preflight_exact_tags_and_only_pinned_endpoint(monkeypatch):
    import io
    import json
    r = runner()
    assert hasattr(r, 'preflight'), 'strict preflight is missing'
    from OpenClawpipe.config import load_config
    config = load_config('c3_heterogeneous_controller')
    requested = []
    tags = sorted({s.model for s in config.models.values()} | {config.controller.model})
    def fetch(url, timeout):
        requested.append(url)
        return io.BytesIO(json.dumps({'models': [{'name': t} for t in tags]}).encode())
    monkeypatch.setattr(r.urllib.request, 'urlopen', fetch)
    assert r.preflight([config])['required_models'] == tags
    assert requested == ['http://127.0.0.1:11439/api/tags']
    tags.remove(config.controller.model)
    with pytest.raises(ValueError, match='missing exact model'):
        r.preflight([config])


def test_protocol_fingerprint_tracks_source_and_case(monkeypatch, tmp_path):
    r = runner()
    assert hasattr(r, 'protocol_snapshot'), 'full protocol snapshot is missing'
    from OpenClawpipe.config import load_config, load_case_study
    config = load_config('c1_homogeneous')
    case = load_case_study('cs1_ucras')
    first = r.protocol_snapshot(config, case)
    assert first['OpenClaw_commit'] == r.OpenClaw_COMMIT
    assert 'pipeline/OpenClawpipe/tasks.py' in first['files']
    assert 'pipeline/configs/c1_homogeneous.yaml' in first['files']
    assert 'case_studies/cs1_ucras/ground_truth.yaml' in first['files']
    import dataclasses
    changed = r.protocol_snapshot(config, dataclasses.replace(case, system_description=case.system_description + ' changed'))
    assert changed['fingerprint'] != first['fingerprint']


def test_validation_never_trusts_complete_label(monkeypatch, tmp_path):
    r = runner()
    assert hasattr(r, 'validate_run'), 'content validation is missing'
    monkeypatch.setattr(r, 'RESULTS_ROOT', tmp_path)
    import json
    (tmp_path / 'manifest.json').write_text(json.dumps({'status': 'complete'}))
    result = r.validate_run(tmp_path)
    assert result['complete'] is False
    assert result['errors']


@pytest.fixture
def complete_run(monkeypatch, tmp_path):
    import dataclasses
    import json
    r = runner()
    monkeypatch.setattr(r, 'RESULTS_ROOT', tmp_path)
    from OpenClawpipe.config import load_config, load_case_study
    from OpenClawpipe.tasks import SIX_STEP_TASKS
    cfg = load_config('c1_homogeneous'); case = load_case_study('cs1_ucras')
    artifacts = {
        'T1': 'FR1: Widget operation. NFR1: Reliable operation.\n@startuml\nactor User\nUser --> (Widget)\n@enduml',
        'T2': 'Use Case ID: UC1\nPreconditions: Ready\nPostconditions: Done\nMain Flow: 1. Use widget\nAlternative Flows: Error',
        'T3': '@startuml\nclass Widget {\n value\n}\nWidget -- Widget : association\n@enduml',
        'T4': '@startuml\nparticipant Widget\nWidget -> Widget : go()\nclass Widget { +go(): void }\n@enduml',
        'T5': '```java\n// File: Widget.java\npackage ucras;\npublic class Widget { public void go() { throw new IllegalStateException(); } }\n```',
        'T6': '```java\n// File: WidgetTest.java\npackage ucras;\nimport org.junit.jupiter.api.Test;\nclass WidgetTest { @Test void fails() { new Widget().go(); } }\n```',
    }
    (tmp_path / 'artifacts').mkdir()
    calls=[]; tasks=[]; flow=[]
    for tid, spec in SIX_STEP_TASKS.items():
        text=artifacts[tid]
        assert spec.validator(text)
        (tmp_path / 'artifacts' / spec.artifact_filename).write_text(text)
        model=cfg.model_for(tid)
        tasks.append({'task_id':tid, 'model':model.litellm_model, 'artifact':text, 'approved':False, 'fallback_used':True, 'attempts':[{'valid':True, 'error':None}], 'reviews':[{'approved':False, 'verdict':'REJECTED: quality'}]})
        flow.append({'task_id':tid, 'upstream':{dep:r.sha256(artifacts[dep]) for dep in spec.upstream}, 'artifact_sha256':r.sha256(text)})
        for phase in ('producer','reviewer'):
            from OpenClawpipe.tasks import review_prompt
            if phase=='reviewer':
                description=review_prompt(spec,text)
                system_prompt=f'{spec.reviewer_role}\nGoal: {spec.reviewer_goal}\nBackstory: {spec.reviewer_backstory}'
                expected_output="Either 'APPROVED' or 'REJECTED: [specific feedback]'"
            else:
                parts=[spec.instructions.format(system_description=case.system_description.strip(),java_package=case.ground_truth.get('java_package','app'))]
                if spec.upstream: parts.append('\n'.join(f'### Upstream artifact — {dep} {SIX_STEP_TASKS[dep].name}\n{artifacts[dep]}\n' for dep in spec.upstream))
                parts.append("Begin your answer directly with the artifact. Do not include commentary, 'Thought:', or reasoning.")
                description='\n\n'.join(parts)
                system_prompt=f'{spec.producer_role}\nGoal: {spec.producer_goal}\nBackstory: {spec.producer_backstory}'
                expected_output=spec.expected_output
            calls.append({'task_id':tid,'phase':phase,'actor':phase,'prompt':description,'seed':1,'temperature':model.temperature,'top_p':model.top_p,'num_ctx':model.num_ctx,'max_tokens':model.max_tokens,'model':model.model,'base_url':model.base_url,'settings':{'temperature':model.temperature,'top_p':model.top_p,'seed':1,'num_ctx':model.num_ctx,'num_predict':model.max_tokens},'description':description,'system_prompt':system_prompt,'expected_output':expected_output,'raw_response':text if phase=='producer' else 'REJECTED: quality','error':None,'tokens':{'prompt_tokens':1,'completion_tokens':1}})
    from OpenClawpipe.javabuild import BuildReport
    build=BuildReport(main_files=['Widget.java'],test_files=['WidgetTest.java'],compile_ok=False,compile_errors=1,compile_log='offline measured compile error',tests_ran=False,tests_total=0,tests_failed=0,tests_errors=0,tests_skipped=0,test_log='not run')
    (tmp_path/'build.json').write_text(json.dumps(build.to_dict()))
    (tmp_path/'trace.json').write_text(json.dumps({'config':cfg.name,'case_study':case.key,'seed':1,'config_fingerprint':cfg.fingerprint(),'max_iterations':cfg.max_iterations,'max_retries':cfg.max_retries,'tasks':tasks}))
    (tmp_path/'model_calls.jsonl').write_text(''.join(json.dumps(c)+'\n' for c in calls))
    (tmp_path/'artifact_flow.json').write_text(json.dumps({'tasks':flow}))
    (tmp_path/'run.log').write_text('offline fixture: compile failure is a measured outcome\n')
    manifest={'config_name':cfg.name,'config':cfg.raw,'case_study':case.key,'seed':1,'status':'complete','protocol':r.protocol_snapshot(cfg,case)}
    (tmp_path/'manifest.json').write_text(json.dumps(manifest))
    evaluation={'case_study':case.key,'config':cfg.name,'seed':1,'completeness':0.0,'consistency':0.3333,'completeness_items':[{'id':q['id'],'text':q['text'],'symbol_hit':False,'judge_hit':False,'score':0.0,'evidence':''} for q in case.requirements],'consistency_detail':{'concepts_total':len(case.concepts),'concepts_in_code':[],'concepts_missing':[c['name'] for c in case.concepts],'operations_total':len(case.operations),'operations_in_code':[],'operations_missing':[o['name'] for o in case.operations],'design_classes_total':1,'design_classes_in_code':['Widget'],'design_classes_missing':[],'concept_trace':0.0,'operation_trace':0.0,'design_trace':1.0},'task_validity':{t:0.5 for t in SIX_STEP_TASKS},'build':build.to_dict()}
    (tmp_path/'evaluation.json').write_text(json.dumps(evaluation))
    r.seal_run(tmp_path)
    return r, tmp_path


def test_validation_rejects_missing_audit_despite_complete_manifest(monkeypatch, tmp_path):
    r=runner()
    monkeypatch.setattr(r, 'RESULTS_ROOT', tmp_path)
    from OpenClawpipe.config import load_config, load_case_study
    import json
    cfg=load_config('c1_homogeneous'); case=load_case_study('cs1_ucras')
    (tmp_path/'manifest.json').write_text(json.dumps({'config_name':cfg.name,'case_study':case.key,'seed':1,'status':'complete','protocol':r.protocol_snapshot(cfg,case)}))
    assert not r.validate_run(tmp_path)['complete']


def test_batch_dry_run_is_canonical_and_network_free(monkeypatch, capsys):
    r=runner()
    assert hasattr(r,'main'), 'CLI is missing'
    monkeypatch.setattr(r.urllib.request,'urlopen',lambda *a,**k: pytest.fail('dry run used network'))
    assert r.main(['batch','--dry-run']) == 0
    lines=capsys.readouterr().out.splitlines()
    assert len(lines)==12
    assert lines[0]=='c1_homogeneous cs1_ucras seed=1'
    assert lines[-1]=='c4_homogeneous_controller cs4_ckms seed=1'


def test_validation_rejects_wrong_task_order(complete_run):
    import json
    r,path=complete_run
    trace=json.loads((path/'trace.json').read_text())
    trace['tasks'].reverse()
    (path/'trace.json').write_text(json.dumps(trace))
    result=r.validate_run(path)
    assert not result['complete']
    assert any('task order' in e for e in result['errors'])


@pytest.mark.parametrize('damage', ['artifact', 'reviewer', 'model', 'settings', 'upstream', 'api_error', 'fingerprint', 'evaluation', 'controller'])
def test_validation_requires_content_and_actual_calls(complete_run, damage):
    import json
    r,path=complete_run
    def change(name, fn):
        p=path/name; data=json.loads(p.read_text()); fn(data); p.write_text(json.dumps(data))
    if damage=='artifact': (path/'artifacts/T6_tests.md').write_text('prose only')
    elif damage=='fingerprint': change('manifest.json',lambda x: x['protocol'].update(fingerprint='wrong'))
    elif damage=='evaluation': change('evaluation.json',lambda x:x.update(completeness=0.99))
    elif damage=='upstream': change('artifact_flow.json',lambda x:x['tasks'][1]['upstream'].update(T1='wrong'))
    elif damage=='controller': (path/'controller_ledger.json').write_text('{}')
    else:
        p=path/'model_calls.jsonl'; rows=[json.loads(x) for x in p.read_text().splitlines()]
        if damage=='reviewer': rows=[c for c in rows if not(c['task_id']=='T6' and c['phase']=='reviewer')]
        elif damage=='model': rows[0]['model']='alias'
        elif damage=='settings': rows[0]['settings']['num_ctx']=512
        elif damage=='api_error': rows[0]['error']='connection failure'
        p.write_text(''.join(json.dumps(c)+'\n' for c in rows))
    assert not r.validate_run(path)['complete'], damage


def test_validation_accepts_measured_quality_failure_with_warnings(complete_run):
    r,path=complete_run
    result=r.validate_run(path)
    assert result['complete'], result['errors']
    assert len(result['warnings'])==6


def test_final_seal_hashes_every_artifact_and_audit_file(complete_run):
    import json
    r,path=complete_run
    assert hasattr(r,'seal_run'), 'final hashes are missing'
    r.seal_run(path)
    hashes=json.loads((path/'audit_hashes.json').read_text())
    assert hashes['manifest.json']==r.sha256((path/'manifest.json').read_bytes())
    assert hashes['artifacts/T6_tests.md']==r.sha256((path/'artifacts/T6_tests.md').read_bytes())
    assert r.validate_run(path)['complete']
    (path/'run.log').write_text('tampered')
    result=r.validate_run(path)
    assert not result['complete']
    assert any('hash' in e for e in result['errors'])


@pytest.mark.parametrize('failure,code,status', [(RuntimeError('offline failure'),1,'failed'), (KeyboardInterrupt(),130,'interrupted')])
def test_single_run_persists_failure_and_never_reuses_directory(monkeypatch,tmp_path,failure,code,status):
    import json
    r=runner()
    assert hasattr(r,'run_one'), 'single-run executor is missing'
    monkeypatch.setattr(r,'RESULTS_ROOT',tmp_path)
    monkeypatch.setattr(r,'preflight',lambda configs:{'offline':True,'available_models':['offline fixture']})
    from OpenClawpipe import pipeline
    class Broken:
        def __init__(self,*args,**kwargs): pass
        def run(self): raise failure
    monkeypatch.setattr(pipeline,'Pipeline',Broken)
    for _ in range(2):
        assert r.run_one('c1_homogeneous','cs1_ucras',results_root=str(tmp_path))==code
    runs=list(tmp_path.glob('c1_homogeneous/cs1_ucras/seed1-*'))
    assert len(runs)==2
    for run in runs:
        manifest=json.loads((run/'manifest.json').read_text())
        assert manifest['status']==status
        assert 'offline failure' in (run/'run.log').read_text() if status=='failed' else 'interrupted' in (run/'run.log').read_text()
        assert (run/'audit_hashes.json').is_file()
        assert not r.validate_run(run)['complete']


def test_single_run_builds_evaluates_validates_and_seals_offline(complete_run,monkeypatch):
    import json
    import shutil
    r,fixture=complete_run
    assert hasattr(r,'run_one'), 'single-run executor is missing'
    from OpenClawpipe import pipeline,javabuild
    from OpenClawpipe.tasks import SIX_STEP_TASKS
    monkeypatch.setattr(r,'preflight',lambda configs:{'offline':True,'available_models':['offline fixture']})
    class OfflinePipeline:
        def __init__(self,config,case,seed,out_dir,log,controller):
            self.out_dir=out_dir
            self.artifacts={t:(fixture/'artifacts'/s.artifact_filename).read_text() for t,s in SIX_STEP_TASKS.items()}
        def run(self):
            shutil.copytree(fixture/'artifacts',self.out_dir/'artifacts')
            for file in ('trace.json','model_calls.jsonl','artifact_flow.json'):
                shutil.copyfile(fixture/file,self.out_dir/file)
    monkeypatch.setattr(pipeline,'Pipeline',OfflinePipeline)
    report=javabuild.BuildReport(**json.loads((fixture/'build.json').read_text()))
    monkeypatch.setattr(javabuild,'build_and_test',lambda *a,**k:report)
    output=fixture/'output'
    assert r.run_one('c1_homogeneous','cs1_ucras',results_root=str(output))==0
    run=next(output.glob('c1_homogeneous/cs1_ucras/seed1-*'))
    assert r.validate_run(run)['complete']
    assert json.loads((run/'manifest.json').read_text())['status']=='complete'


def test_batch_resume_skips_only_content_validated_matching_cell(complete_run,monkeypatch):
    import shutil
    import json
    r,fixture=complete_run
    output=fixture/'batch_output'
    valid=output/'c1_homogeneous/cs1_ucras/seed1-prior'
    valid.mkdir(parents=True)
    for p in fixture.iterdir():
        if p==output: continue
        if p.is_dir(): shutil.copytree(p,valid/p.name)
        else: shutil.copyfile(p,valid/p.name)
    failed=output/'c2_heterogeneous/cs1_ucras/seed1-prior'
    failed.mkdir(parents=True)
    (failed/'manifest.json').write_text(json.dumps({'status':'complete'}))
    seen=[]
    monkeypatch.setattr(r,'run_one',lambda config,case,**kwargs:seen.append((config,case)) or 0)
    assert r.main(['batch','--resume','--results-root',str(output)])==0
    assert len(seen)==11
    assert ('c1_homogeneous','cs1_ucras') not in seen
    assert ('c2_heterogeneous','cs1_ucras') in seen
    monkeypatch.setattr(r,'run_one',lambda *a,**k:130)
    assert r.main(['batch','--results-root',str(output)])==130


def test_cli_run_and_validate_dispatch_without_hidden_generation(complete_run,monkeypatch):
    r,path=complete_run
    calls=[]
    monkeypatch.setattr(r,'run_one',lambda *a,**kw:calls.append((a,kw)) or 0)
    assert r.main(['run','--config','c1_homogeneous','--case','cs1_ucras'])==0
    assert calls[0][0]==('c1_homogeneous','cs1_ucras')
    assert r.main(['validate','--run',str(path)])==0
    assert len(calls)==1


def test_cli_preflight_checks_all_canonical_configs_only(monkeypatch,capsys):
    r=runner(); seen=[]
    monkeypatch.setattr(r,'preflight',lambda configs: seen.extend(c.name for c in configs) or {'required_models':[]})
    assert r.main(['preflight'])==0
    assert seen==list(r.CONFIGS)
    assert 'required_models' in capsys.readouterr().out


@pytest.mark.parametrize('script,arguments', [('run_OpenClaw.sh',['run','--config','c1_homogeneous','--case','cs1_ucras']),('run_all_experiments.sh',['--dry-run'])])
def test_shell_wrappers_isolate_environment_and_propagate_failures(tmp_path,script,arguments):
    import os
    import shutil
    import subprocess
    assert (ROOT/script).is_file(), 'isolated shell wrapper missing'
    shutil.copyfile(ROOT/script,tmp_path/script)
    (tmp_path/'.venv-OpenClow/bin').mkdir(parents=True)
    fake=tmp_path/'.venv-OpenClow/bin/python'
    fake.write_text('#!/usr/bin/env python3\nimport os,sys\nprint("ARGV:"," ".join(sys.argv[1:]))\nfor k in ["OpenClaw_HOME","OpenClaw_SOURCE","OpenClaw_DISABLE_LAZY_INSTALLS","PYTHONDONTWRITEBYTECODE","PYTHONPATH","OLLAMA_HOST"]: print(k+"="+os.environ.get(k,""))\nsys.exit(7)\n')
    fake.chmod(0o755)
    result=subprocess.run(['bash',str(tmp_path/script),*arguments],cwd=tmp_path,capture_output=True,text=True)
    assert result.returncode==7,result.stderr
    assert 'OpenClaw_HOME='+str(tmp_path/'.OpenClow-experiment-home') in result.stdout
    assert 'OpenClaw_SOURCE='+str(tmp_path/'.OpenClow-source') in result.stdout
    assert 'OLLAMA_HOST=127.0.0.1:11439' in result.stdout
    assert 'OpenClaw_DISABLE_LAZY_INSTALLS=1' in result.stdout
    assert 'PYTHONDONTWRITEBYTECODE=1' in result.stdout
    assert str(tmp_path/'pipeline')+':'+str(tmp_path/'.OpenClow-source') in result.stdout
    assert len(list((tmp_path/'results_OpenClaw/_launch_logs').glob('*.log')))==1
    assert (' batch --dry-run' in result.stdout) if script=='run_all_experiments.sh' else (' run --config' in result.stdout)


def test_python_entrypoint_dry_run_is_exercisable_without_models():
    import subprocess
    result=subprocess.run([str(ROOT/'.venv-OpenClow/bin/python'),str(ROOT/'OpenClaw_experiment.py'),'batch','--dry-run'],capture_output=True,text=True)
    assert result.returncode==0,result.stderr
    assert len(result.stdout.splitlines())==12


@pytest.mark.parametrize('field,value', [('actor','invented'),('system_prompt','changed persona'),('description','changed prompt'),('prompt','changed audit'),('expected_output','changed expected'),('seed',2)])
def test_resealed_bad_prompt_or_actor_is_not_completion(complete_run,field,value):
    import json
    r,path=complete_run
    p=path/'model_calls.jsonl';rows=[json.loads(x) for x in p.read_text().splitlines()]
    rows[0][field]=value
    p.write_text(''.join(json.dumps(x)+'\n' for x in rows))
    r.seal_run(path)
    assert not r.validate_run(path)['complete']


def test_protocol_covers_all_cases_runner_and_vendored_commit(monkeypatch):
    r=runner()
    from OpenClawpipe.config import load_config,load_case_study
    snap=r.protocol_snapshot(load_config('c1_homogeneous'),load_case_study('cs1_ucras'))
    for case in r.CASES:
        assert f'case_studies/{case}/ground_truth.yaml' in snap['files']
        assert f'case_studies/{case}/system_description.md' in snap['files']
    for file in ('OpenClaw_experiment.py','run_OpenClaw.sh','run_all_experiments.sh'):
        assert file in snap['files']
    assert hasattr(r,'verify_OpenClaw_source'), 'vendored commit verification missing'
    assert r.verify_OpenClaw_source()==r.OpenClaw_COMMIT


@pytest.mark.parametrize('config', ['c1_homogeneous','c2_heterogeneous','c3_heterogeneous_controller','c4_homogeneous_controller'])
def test_real_six_task_OpenClaw_runner_with_offline_native_transport(complete_run,monkeypatch,config):
    import json
    r,fixture=complete_run
    from OpenClawpipe import runtime,javabuild
    from OpenClawpipe.tasks import SIX_STEP_TASKS
    texts={t:(fixture/'artifacts'/s.artifact_filename).read_text() for t,s in SIX_STEP_TASKS.items()}
    def post(url,payload):
        assert url=='http://127.0.0.1:11439/api/chat'
        prompt=payload['messages'][-1]['content']
        if prompt.startswith('Review the following'): text='APPROVED'
        elif prompt.startswith('You are checking one software artifact'): text='CONSISTENT'
        else:
            ids=[tid for tid,spec in SIX_STEP_TASKS.items() if prompt.endswith('Expected output:\n'+spec.expected_output)]
            assert len(ids)==1, prompt[-500:]
            text=texts[ids[0]]
        return {'model':payload['model'],'message':{'role':'assistant','content':text},'done':True,'done_reason':'stop','prompt_eval_count':10,'eval_count':5}
    monkeypatch.setattr(runtime,'_post_json',post)
    monkeypatch.setattr(r,'preflight',lambda configs:{'offline':True,'available_models':['offline fixture']})
    report=javabuild.BuildReport(**json.loads((fixture/'build.json').read_text()))
    monkeypatch.setattr(javabuild,'build_and_test',lambda *a,**k:report)
    output=fixture/'actual_runner'
    assert r.run_one(config,'cs1_ucras',results_root=str(output))==0
    run=next(output.glob(config+'/cs1_ucras/seed1-*'))
    assert r.validate_run(run)['complete']
    calls=[json.loads(x) for x in (run/'model_calls.jsonl').read_text().splitlines()]
    assert {c['task_id'] for c in calls if c['actor']=='reviewer'}==set(SIX_STEP_TASKS)
    assert (run/'controller_ledger.json').exists()==('controller' in config)
    if 'controller' in config:
        # Even resealing cannot make a malformed controller audit count as complete.
        (run/'controller_ledger.json').write_text('{"present": true}')
        r.seal_run(run)
        assert not r.validate_run(run)['complete']


@pytest.mark.parametrize('damage',['producer_raw','review_rubric','numeric_bool','review_trace'])
def test_resealed_content_requires_raw_provenance_and_numeric_evaluation(complete_run,damage):
    import json
    r,path=complete_run
    if damage=='numeric_bool':
        p=path/'evaluation.json';data=json.loads(p.read_text());data['completeness']=False;p.write_text(json.dumps(data))
    elif damage=='review_trace':
        p=path/'trace.json';data=json.loads(p.read_text());data['tasks'][0]['reviews'][0]['verdict']='APPROVED';p.write_text(json.dumps(data))
    else:
        p=path/'model_calls.jsonl';rows=[json.loads(x) for x in p.read_text().splitlines()]
        if damage=='producer_raw': rows[0]['raw_response']='different generated text'
        else: rows[1]['description']='Review with a different rubric';rows[1]['prompt']=rows[1]['description']
        p.write_text(''.join(json.dumps(x)+'\n' for x in rows))
    r.seal_run(path)
    assert not r.validate_run(path)['complete']


def test_malformed_trace_never_raises_or_counts_as_complete(complete_run):
    import json
    r,path=complete_run
    p=path/'trace.json';data=json.loads(p.read_text());data['tasks']=[];p.write_text(json.dumps(data))
    r.seal_run(path)
    result=r.validate_run(path)
    assert not result['complete']


def test_results_are_confined_to_results_OpenClaw(tmp_path):
    r = runner()
    assert r.safe_results_root(None) == ROOT / 'results_OpenClaw'
    assert r.safe_results_root(str(ROOT / 'results_OpenClaw' / 'pilot')) == ROOT / 'results_OpenClaw' / 'pilot'
    for unsafe in [ROOT / 'pipeline/results', ROOT / 'results', tmp_path]:
        with pytest.raises(ValueError, match='results_OpenClaw'):
            r.safe_results_root(str(unsafe))
