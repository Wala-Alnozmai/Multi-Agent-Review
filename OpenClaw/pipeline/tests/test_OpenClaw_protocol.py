"""Active frozen protocol assertions and real build/evaluation checks."""
from __future__ import annotations
import dataclasses
import json
from pathlib import Path
import pytest
from OpenClawpipe.config import load_config, load_case_study, available_case_studies
from OpenClawpipe.tasks import SIX_STEP_ORDER, SIX_STEP_TASKS
from OpenClawpipe.pipeline import Pipeline
from OpenClawpipe.controller import Controller
from OpenClawpipe import runtime, javabuild
from OpenClawpipe.evaluate import evaluate_run

NAMES=['c1_homogeneous','c2_heterogeneous','c3_heterogeneous_controller','c4_homogeneous_controller']
HETERO=['granite3.3:8b','granite3.3:8b','mistral:7b','mistral:7b','deepseek-coder:6.7b','qwen2.5-coder:7b-instruct-q4_K_M']

@pytest.mark.parametrize('name',NAMES)
def test_exact_six_task_models_and_controller_enablement(name,tmp_path):
    cfg=load_config(name)
    assert cfg.task_ids==SIX_STEP_ORDER==['T1','T2','T3','T4','T5','T6']
    expected=HETERO if name.startswith(('c2','c3')) else ['llama3:8b']*6
    assert [cfg.model_for(t).model for t in SIX_STEP_ORDER]==expected
    enabled=name.startswith(('c3','c4'))
    assert (cfg.controller is not None)==enabled
    assert cfg.orchestrator_mode==enabled
    case=load_case_study('cs1_ucras')
    ctrl=Controller(cfg.controller,case,1,cfg.controller_policy,log=lambda _:None,tasks_map=SIX_STEP_TASKS) if enabled else None
    pipe=Pipeline(cfg,case,1,tmp_path,log=lambda _:None,controller=ctrl)
    assert (pipe.orchestrator is not None)==enabled
    assert (pipe.controller is not None)==enabled
    if enabled:
        assert cfg.controller.model==('gemma2:9b-instruct-q6_K' if name.startswith('c3') else 'llama3:8b')
    for t in SIX_STEP_ORDER:
        producer,reviewer=pipe._producer(SIX_STEP_TASKS[t]),pipe._reviewer(SIX_STEP_TASKS[t])
        assert producer.llm==reviewer.llm==cfg.model_for(t).with_seed(1)
        spec=producer.llm
        assert (spec.base_url,spec.seed,spec.temperature,spec.top_p,spec.num_ctx,spec.max_tokens)==('http://127.0.0.1:11439',1,0.0,1.0,8192,4096)
    assert (cfg.max_iterations,cfg.max_retries,cfg.upstream_char_limit)==(5,5,None)


def test_exact_task_names_inputs_and_filenames():
    assert [SIX_STEP_TASKS[t].name for t in SIX_STEP_ORDER]==['Use Case Modeling','Use Case Specification','Domain Modeling','Design Modeling','Java Implementation','JUnit 5 Testing']
    assert [SIX_STEP_TASKS[t].upstream for t in SIX_STEP_ORDER]==[(),('T1',),('T2',),('T3',),('T4',),('T5',)]
    assert [SIX_STEP_TASKS[t].artifact_filename for t in SIX_STEP_ORDER]==['T1_use_case_model.md','T2_use_case_spec.md','T3_domain_model.md','T4_design_model.md','T5_implementation.md','T6_tests.md']
    assert available_case_studies()==['cs1_ucras','cs2_shems','cs4_ckms']

@pytest.mark.parametrize('key',['cs1_ucras','cs2_shems','cs4_ckms'])
def test_cases_hide_rationale_and_retain_grading_anchors(key):
    case=load_case_study(key)
    assert case.system_description and case.requirements and case.concepts and case.operations
    assert 'Academic Case-Selection Rationale' not in case.system_description
    assert 'Why this domain' not in case.system_description

@pytest.mark.parametrize('port',['http://127.0.0.1:11434','http://localhost:11439','http://example.com:11439'])
def test_transport_rejects_every_other_endpoint(port,tmp_path):
    cfg=load_config('c1_homogeneous')
    spec=dataclasses.replace(cfg.model_for('T1'),base_url=port)
    descriptor=runtime.Agent('Producer','Role','Goal','Backstory',spec,out_dir=tmp_path)
    with pytest.raises(ValueError,match='11439'):
        runtime.run_single(descriptor,'prompt','expected')


def test_real_maven_generated_tests_and_evaluation_files(tmp_path):
    cfg=load_config('c1_homogeneous'); case=load_case_study('cs1_ucras')
    impl='```java\n// File: Student.java\npublic class Student { public String getId() { return "s1"; } }\n```'
    tests='```java\n// File: StudentTest.java\nimport org.junit.jupiter.api.Test;\nimport static org.junit.jupiter.api.Assertions.*;\npublic class StudentTest { @Test void id() { assertEquals("s1",new Student().getId()); } }\n```'
    report=javabuild.build_and_test(impl,tests,'ucras',tmp_path/'java')
    assert report.compile_ok,report.compile_log
    assert report.tests_ran and report.tests_total==1 and report.tests_failed==report.tests_errors==0
    assert list((tmp_path/'java/target/classes/ucras').glob('Student.class'))
    assert list((tmp_path/'java/target/surefire-reports').glob('TEST-*.xml'))
    (tmp_path/'artifacts').mkdir()
    for t in SIX_STEP_ORDER:
        text=impl if t=='T5' else tests if t=='T6' else 'class Student'
        (tmp_path/'artifacts'/SIX_STEP_TASKS[t].artifact_filename).write_text(text)
    (tmp_path/'trace.json').write_text(json.dumps({'tasks':[]}))
    javabuild.write_report(report,tmp_path/'build.json')
    ev=evaluate_run(tmp_path,cfg,case,1,report,use_judge=False)
    saved=json.loads((tmp_path/'evaluation.json').read_text())
    assert saved==ev.to_dict()
    assert 'completeness' in saved and 'consistency' in saved
