"""Offline tests for the experiment-owned OpenClow migration."""
import ast
import importlib
import pathlib
import sys
import json
import pytest
import dataclasses
import hashlib
import socket


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    def denied(*args, **kwargs):
        raise RuntimeError('Offline tests prohibit real network access')
    monkeypatch.setattr(socket.socket, 'connect', denied)


def test_controller_calls_and_revisions_use_assigned_models_with_final_handoff(tmp_path, monkeypatch):
    from OpenClawpipe.controller import Controller
    from OpenClawpipe.config import load_config
    from OpenClawpipe.tasks import SIX_STEP_TASKS
    cfg = load_config('c3_heterogeneous_controller')
    pipe = make_pipeline(tmp_path)
    ctrl = Controller(cfg.controller, pipe.case_study, 7, policy={'checks': ['cross_phase'], 'max_consistency_rounds': 2}, log=lambda _: None, tasks_map=SIX_STEP_TASKS)
    ctrl.bind_output_dir(tmp_path)
    pipe.controller = ctrl
    revised = ARTIFACTS['T2'].strip() + '\nUC1: aligned register operation'
    mock_native(monkeypatch, [ARTIFACTS['T1'], 'APPROVED', ARTIFACTS['T2'], 'APPROVED', 'INCONSISTENT: preserve UC1', revised, 'CONSISTENT'])
    pipe.run_task('T1')
    result = pipe.run_task('T2')
    assert result.artifact == revised
    assert any(entry.revised for entry in ctrl.ledger if entry.task_id == 'T2')
    rows = [json.loads(line) for line in (tmp_path / 'model_calls.jsonl').read_text().splitlines()]
    checks = [row for row in rows if row['actor'] == 'controller']
    assert len(checks) == 2
    assert all(row['task_id'] == 'T2' and row['model'] == cfg.controller.model for row in checks)
    revision = rows[-2]
    assert revision['actor'] == 'producer' and revision['model'] == cfg.model_for('T2').model
    assert '### Current artifact to correct' in revision['prompt']
    assert 'preserve UC1' in revision['prompt']
    flow = json.loads((tmp_path / 'artifact_flow.json').read_text())
    assert flow['tasks'][-1]['artifact_sha256'] == hashlib.sha256(revised.encode()).hexdigest()

def test_orchestrator_preserves_delegation_contracts_and_reports(tmp_path, monkeypatch):
    from OpenClawpipe.config import load_config, load_case_study
    from OpenClawpipe.pipeline import Pipeline
    cfg = dataclasses.replace(load_config('c3_heterogeneous_controller'), max_iterations=1, max_retries=1, orchestrator_mode=True, orchestrator_policy={'enforce_handoff_contracts': False, 'fail_fast': False})
    pipe = Pipeline(cfg, load_case_study('cs1_ucras'), 7, tmp_path, log=lambda _: None)
    mock_native(monkeypatch, [v for artifact in ARTIFACTS.values() for v in (artifact, 'APPROVED')])
    results = pipe.run()
    assert list(results) == list(ARTIFACTS)
    assert pipe.orchestrator.artifacts == pipe.artifacts
    assert len(pipe.orchestrator.validations) == 6
    assert (tmp_path / 'orchestrator_report.json').is_file()
    assert len((tmp_path / 'model_calls.jsonl').read_text().splitlines()) == 12
    assert pipe.config.controller.model == cfg.controller.model


def test_evaluation_is_local_and_judge_free_by_default(tmp_path, monkeypatch):
    from OpenClawpipe.evaluate import evaluate_run
    pipe = make_pipeline(tmp_path)
    mock_native(monkeypatch, [v for artifact in ARTIFACTS.values() for v in (artifact, 'APPROVED')])
    pipe.run()
    before = (tmp_path / 'model_calls.jsonl').read_text()
    result = evaluate_run(tmp_path, pipe.config, pipe.case_study, 7, use_judge=False)
    assert result.config == pipe.config.name
    assert (tmp_path / 'evaluation.json').is_file()
    assert (tmp_path / 'model_calls.jsonl').read_text() == before


def test_optional_judge_uses_real_loop_and_records_raw_audit(tmp_path, monkeypatch):
    from OpenClawpipe.evaluate import Judge
    from OpenClawpipe.config import ModelSpec
    judge = Judge(ModelSpec(model='llama3:8b', base_url='http://127.0.0.1:11439', num_ctx=8192), 7)
    judge.bind_output_dir(tmp_path)
    mock_native(monkeypatch, ['VERDICT: YES\nREASON: Student.register returns true'])
    verdict, raw = judge.ask('Does register succeed?', ARTIFACTS['T5'], 'register')
    assert verdict and 'Student.register' in raw
    row = json.loads((tmp_path / 'model_calls.jsonl').read_text())
    assert row['actor'] == 'controller' and row['task_id'] == 'judge:register'
    assert row['raw_response'] == raw


def test_model_transport_errors_are_audited_and_never_fall_back(tmp_path, monkeypatch):
    from OpenClawpipe import runtime
    from OpenClawpipe.config import ModelSpec
    agent = runtime.Agent('Producer', 'Expert', 'Goal', 'History', ModelSpec(model='llama3:8b', base_url='http://127.0.0.1:11439', num_ctx=8192, seed=7), task_id='T1', out_dir=tmp_path, phase='producer')
    mock_native(monkeypatch, [RuntimeError('mock outage')])
    with pytest.raises(RuntimeError, match='mock outage'):
        runtime.run_single(agent, 'unchanged prompt', 'unchanged expected')
    rows = [json.loads(line) for line in (tmp_path / 'model_calls.jsonl').read_text().splitlines()]
    assert len(rows) == 1
    assert rows[0]['error'] == 'RuntimeError: mock outage'
    assert rows[0]['model'] == 'llama3:8b'


def test_pipeline_invalid_retry_review_feedback_and_longest_valid_fallback(tmp_path, monkeypatch):
    pipe = make_pipeline(tmp_path)
    pipe.config = dataclasses.replace(pipe.config, max_iterations=2, max_retries=2)
    longest = ARTIFACTS['T1'].strip() + '\nExtra concrete details that make this artifact longer.'
    shorter = ARTIFACTS['T1'].strip()
    mock_native(monkeypatch, ['invalid', longest, 'REJECTED: retain UC1', shorter, 'REJECTED: still wrong'])
    result = pipe.run_task('T1')
    assert result.artifact == longest
    assert not result.approved and result.fallback_used
    assert [(a.iteration, a.retry, a.valid) for a in result.attempts] == [(1, 1, False), (1, 2, True), (2, 1, True)]
    rows = [json.loads(line) for line in (tmp_path / 'model_calls.jsonl').read_text().splitlines()]
    assert len(rows) == 5
    assert 'previous output was not a usable' in rows[1]['prompt']
    assert 'retain UC1' in rows[3]['prompt']
    assert rows[2]['actor'] == rows[4]['actor'] == 'reviewer'


def test_pipeline_binds_controller_output_automatically(tmp_path):
    from OpenClawpipe.config import load_config, load_case_study
    from OpenClawpipe.controller import Controller
    from OpenClawpipe.pipeline import Pipeline
    from OpenClawpipe.tasks import SIX_STEP_TASKS
    cfg = load_config('c3_heterogeneous_controller')
    case = load_case_study('cs1_ucras')
    ctrl = Controller(cfg.controller, case, 7, tasks_map=SIX_STEP_TASKS, log=lambda _: None)
    Pipeline(cfg, case, 7, tmp_path, log=lambda _: None, controller=ctrl)
    assert ctrl.agent.out_dir == tmp_path


def test_real_agent_is_isolated_and_has_no_hidden_recovery(tmp_path, monkeypatch):
    from OpenClawpipe import runtime
    from OpenClawpipe.config import ModelSpec
    cls = runtime._load_agent_class()
    original = cls.run_conversation
    inspected = []
    def observed(self, *args, **kwargs):
        assert not self.compression_enabled
        assert self._persist_disabled
        assert self._api_max_retries == 1
        assert self._auto_recovery_cycles == 0
        assert not self._fallback_chain and not self.tools
        inspected.append(True)
        return original(self, *args, **kwargs)
    monkeypatch.setattr(cls, 'run_conversation', observed)
    mock_native(monkeypatch, ['raw'])
    agent = runtime.Agent('Producer', 'Expert', 'Goal', 'History', ModelSpec(model='llama3:8b', base_url='http://127.0.0.1:11439', num_ctx=8192), task_id='T1', out_dir=tmp_path)
    assert runtime.run_single(agent, 'prompt', 'expected')[0] == 'raw'
    assert inspected == [True]


def test_empty_completion_is_returned_without_OpenClaw_recovery_calls(tmp_path, monkeypatch):
    from OpenClawpipe import runtime
    from OpenClawpipe.config import ModelSpec
    mock_native(monkeypatch, ['', 'unwanted recovery'])
    agent = runtime.Agent('Producer', 'Expert', 'Goal', 'History', ModelSpec(model='llama3:8b', base_url='http://127.0.0.1:11439', num_ctx=8192), task_id='T1', out_dir=tmp_path)
    assert runtime.run_single(agent, 'prompt', 'expected') == ('', 10, 5)
    rows = [json.loads(line) for line in (tmp_path / 'model_calls.jsonl').read_text().splitlines()]
    assert len(rows) == 1
    assert rows[0]['raw_response'] == ''


ARTIFACTS = {
 'T1': 'FR1: Register. NFR1: Secure. UC1: Register\n@startuml\nactor Student\nStudent --> (Register)\n@enduml\n',
 'T2': 'Use Case ID: UC1\nPreconditions: Ready\nPostconditions: Registered\nMain Flow: 1. Register\nAlternative Flows: fail\nregister(id: String): boolean\n',
 'T3': 'UC1 domain\n@startuml\nclass Student {\n id\n}\nclass Course\nStudent -- Course\n@enduml\n',
 'T4': 'UC1 design\n@startuml\nparticipant Student\nStudent -> Course: register()\n@enduml\n@startuml\nclass Student {\n+register(): boolean\n}\n@enduml\n',
 'T5': '```java\n// File: Student.java\npackage app;\nimport java.util.*;\npublic class Student { public boolean register() { return true; } }\n```\n',
 'T6': '```java\n// File: StudentTest.java\npackage app;\nimport org.junit.jupiter.api.*;\nimport static org.junit.jupiter.api.Assertions.*;\npublic class StudentTest { @Test void registers() { assertTrue(new Student().register()); } }\n```\n',
}


def mock_native(monkeypatch, answers):
    from OpenClawpipe import runtime
    stream = iter(answers)
    def post(url, payload):
        text = next(stream)
        if isinstance(text, Exception):
            raise text
        return {'model': payload['model'], 'message': {'role': 'assistant', 'content': text}, 'done': True, 'prompt_eval_count': 10, 'eval_count': 5}
    monkeypatch.setattr(runtime, '_post_json', post)


def make_pipeline(tmp_path, **overrides):
    from OpenClawpipe.config import load_config, load_case_study
    from OpenClawpipe.pipeline import Pipeline
    config = dataclasses.replace(load_config('c2_heterogeneous'), max_iterations=1, max_retries=1, orchestrator_mode=False, **overrides)
    return Pipeline(config, load_case_study('cs1_ucras'), 7, tmp_path, log=lambda _: None)


def test_six_step_real_loop_preserves_prompts_models_dependencies_and_hashes(tmp_path, monkeypatch):
    from OpenClawpipe.tasks import SIX_STEP_TASKS, review_prompt
    pipe = make_pipeline(tmp_path)
    mock_native(monkeypatch, [v for artifact in ARTIFACTS.values() for v in (artifact, 'APPROVED')])
    results = pipe.run()
    assert list(results) == list(ARTIFACTS)
    rows = [json.loads(line) for line in (tmp_path / 'model_calls.jsonl').read_text().splitlines()]
    assert len(rows) == 12
    for index, (task, artifact) in enumerate(ARTIFACTS.items()):
        producer, reviewer = rows[index*2:index*2+2]
        assert producer['task_id'] == reviewer['task_id'] == task
        assert producer['actor'] == 'producer' and reviewer['actor'] == 'reviewer'
        assert producer['model'] == reviewer['model'] == pipe.config.model_for(task).model
        assert producer['prompt'] == pipe._producer_prompt(SIX_STEP_TASKS[task], '')
        assert reviewer['prompt'] == review_prompt(SIX_STEP_TASKS[task], artifact.strip())
        assert results[task].approved and not results[task].fallback_used
        assert results[task].artifact == artifact.strip()
        assert producer['seed'] == 7 and producer['num_ctx'] == 8192
        for row, descriptor in ((producer, pipe._producer(SIX_STEP_TASKS[task])), (reviewer, pipe._reviewer(SIX_STEP_TASKS[task]))):
            assert row['messages'] == [{'role': 'system', 'content': descriptor.system_prompt}, {'role': 'user', 'content': row['prompt'] + '\n\nExpected output:\n' + row['expected_output']}]
    flow = json.loads((tmp_path / 'artifact_flow.json').read_text())
    for record in flow['tasks']:
        task = record['task_id']
        assert record['artifact_sha256'] == hashlib.sha256(results[task].artifact.encode()).hexdigest()
        assert record['upstream'] == {dep: hashlib.sha256(results[dep].artifact.encode()).hexdigest() for dep in SIX_STEP_TASKS[task].upstream}


def test_real_OpenClaw_loop_native_transport_and_raw_audit(tmp_path, monkeypatch):
    from OpenClawpipe import runtime
    from OpenClawpipe.config import ModelSpec
    seen = []
    def post(url, payload):
        seen.append((url, payload))
        return {'model': payload['model'], 'message': {'role': 'assistant', 'content': 'raw answer'}, 'done': True, 'done_reason': 'stop', 'prompt_eval_count': 12, 'eval_count': 4}
    monkeypatch.setattr(runtime, '_post_json', post)
    agent = runtime.Agent(name='Producer', role='Expert', goal='Goal', backstory='History', llm=ModelSpec(model='llama3:8b', base_url='http://127.0.0.1:11439', num_ctx=8192, seed=7), task_id='T1', out_dir=tmp_path)
    raw, p, c = runtime.run_single(agent, 'original prompt', 'original expected')
    assert (raw, p, c) == ('raw answer', 12, 4)
    assert len(seen) == 1
    url, payload = seen[0]
    assert url == 'http://127.0.0.1:11439/api/chat'
    assert payload['model'] == 'llama3:8b'
    assert payload['options'] == {'temperature': 0.0, 'top_p': 1.0, 'seed': 7, 'num_ctx': 8192}
    assert payload['messages'] == [{'role': 'system', 'content': 'Expert\nGoal: Goal\nBackstory: History'}, {'role': 'user', 'content': 'original prompt\n\nExpected output:\noriginal expected'}]
    row = json.loads((tmp_path / 'model_calls.jsonl').read_text())
    assert row['description'] == 'original prompt'
    assert row['expected_output'] == 'original expected'
    assert row['raw_response'] == 'raw answer'
    assert row['task_id'] == 'T1'
    assert row['engine'] == 'run_agent.AIAgent.run_conversation'
    assert row['tokens'] == {'prompt_tokens': 12, 'completion_tokens': 4}

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def test_protocol_method_asts_are_stable():
    expected = json.loads((ROOT / 'tests/protocol_ast_hashes.json').read_text())
    methods = {
        'pipeline': ('_upstream_block', '_producer_prompt', 'run_task', 'revise_artifact', 'run', 'run_single_task'),
        'controller': ('_traceability_findings', '_is_code_task', '_is_impl_task', '_schema_findings', 'on_artifact', 'adopt_ledger', 'write_ledger'),
        'orchestrator': ('orchestrate', '_delegate_phase', '_validate_handoff', '_generate_integration_report', 'write_report'),
        'evaluate': ('_parse_verdict', '_symbol_present', '_name_present', '_final_code', 'evaluate_completeness', 'evaluate_consistency', 'baseline_task_validity'),
    }
    for module, names in methods.items():
        tree = ast.parse((ROOT / 'OpenClawpipe' / (module + '.py')).read_text())
        functions = {node.name: ast.dump(node) for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)}
        for name in names:
            assert hashlib.sha256(functions[name].encode()).hexdigest() == expected['methods'][module][name], (module, name)


def test_both_controller_and_orchestrator_run_in_same_pipeline(tmp_path, monkeypatch):
    from OpenClawpipe.config import load_config, load_case_study
    from OpenClawpipe.controller import Controller
    from OpenClawpipe.pipeline import Pipeline
    from OpenClawpipe.tasks import SIX_STEP_TASKS
    cfg = dataclasses.replace(load_config('c3_heterogeneous_controller'), max_iterations=1, max_retries=1, orchestrator_mode=True, orchestrator_policy={'enforce_handoff_contracts': False, 'fail_fast': False})
    case = load_case_study('cs1_ucras')
    ctrl = Controller(cfg.controller, case, 7, policy={'checks': ['cross_phase']}, tasks_map=SIX_STEP_TASKS, log=lambda _: None)
    pipe = Pipeline(cfg, case, 7, tmp_path, log=lambda _: None, controller=ctrl)
    answers = []
    for task, artifact in ARTIFACTS.items():
        answers.extend([artifact, 'APPROVED'])
        if task != 'T1':
            answers.append('CONSISTENT')
    mock_native(monkeypatch, answers)
    assert len(pipe.run()) == 6
    assert len(ctrl.ledger) == 6 and len(pipe.orchestrator.validations) == 6
    rows = [json.loads(line) for line in (tmp_path / 'model_calls.jsonl').read_text().splitlines()]
    assert len(rows) == 17 and sum(row['actor'] == 'controller' for row in rows) == 5
    ctrl.write_ledger(tmp_path / 'controller_ledger.json')
    assert (tmp_path / 'controller_ledger.json').is_file()


def test_self_contained_preservation_modules():
    target = ROOT / 'OpenClawpipe'
    assert target.is_dir(), 'OpenClow migration package is missing'
    expected = json.loads((ROOT / 'tests/protocol_ast_hashes.json').read_text())
    for name, digest in expected['modules'].items():
        module = importlib.import_module('OpenClawpipe.' + name)
        source = pathlib.Path(module.__file__).read_text()
        assert hashlib.sha256(ast.dump(ast.parse(source)).encode()).hexdigest() == digest
    for name in ('config', 'javabuild'):
        assert importlib.import_module('OpenClawpipe.' + name)
    for file in target.glob('*.py'):
        for node in ast.walk(ast.parse(file.read_text())):
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                names = [x.name for x in node.names] if isinstance(node, ast.Import) else [node.module or '']
                assert not any(n.startswith('crew' + 'ai') for n in names)
