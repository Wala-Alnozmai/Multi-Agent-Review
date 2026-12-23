# Experiment-owned OpenClow embedding

This self-contained package owns configuration loading, the six-task registry,
validators, verdict parsing, contracts, Java build and reporting. It controls
producer/reviewer feedback, retries, fallback, controller revisions and
orchestrator handoff validation.

## Public APIs

- `OpenClawpipe.pipeline.Pipeline(config, case_study, seed, out_dir, log=print,
  controller=None).run()` returns the `dict[str, TaskResult]`.
- `OpenClawpipe.controller.Controller(spec, case_study, seed, policy=None,
  log=print, tasks_map=None)` provides the controller API and ledger.
  `bind_output_dir(run_dir)` binds model auditing; passing it to `Pipeline`
  binds it automatically. Call `write_ledger(run_dir / 'controller_ledger.json')`
  to persist the ledger.
- `OpenClawpipe.evaluate.evaluate_run(...)` and
  `OpenClawpipe.javabuild.build_and_test(...)` retain their signatures.
  Optional evaluator judge calls also run through OpenClow; active configs use
  no judge.

The parent runner owns fresh whole-cell reruns/resume. Do not use
`adopt_completed` for partial orchestrated-cell splicing: resume requires whole-cell completion validation.

## Runtime isolation and transport

`runtime.run_single` loads `run_agent.AIAgent` from repository `.OpenClow-source`
(or explicit `OpenClaw_SOURCE`) and calls its real `run_conversation` method.
Use the experiment-owned `.venv-OpenClow` and isolated `OpenClaw_HOME`, with
`OpenClaw_DISABLE_LAZY_INSTALLS=1` and `PYTHONDONTWRITEBYTECODE=1`.

Every invocation starts an independent, tool-free conversation. Memory, project
context, SOUL, background review, compression, persistence, API retries,
auto-recovery, checkpoints, and model fallback are disabled. Prompt assembly is
experiment-owned: system text is the existing role, goal and backstory; user
text is the unchanged task description followed by the existing expected output.
No general-purpose OpenClow identity or timestamp is added.

The pinned OpenClow implementation creates request-local clients, so the native
Ollama bridge replaces `_create_request_openai_client`, not just the pooled
constructor client. The real OpenClow loop still prepares and processes its model
turn. The bridge only adapts OpenAI-shaped HTTP calls/results to native
`POST http://127.0.0.1:11439/api/chat`, forwarding exact configured model tags,
seed, temperature, top_p, num_ctx and num_predict. No model aliases are created;
no server is started; other endpoint/provider settings are refused.

The pinned OpenClow constructor enforces a 64K minimum for tool-calling agents.
This tool-free frozen experiment requires 8192. A narrowly scoped constructor
patch suppresses that admission check only; it does not raise or change the
served context. Native requests explicitly send `num_ctx=8192`. OpenClow source
is never modified. Streaming and tool calls are refused at the bridge.

## Audit schemas

`model_calls.jsonl` appends one JSON record per native model invocation:

- `task_id`: T1–T6; optional judge labels use `judge:<label>`.
- `actor`: `producer`, `reviewer`, or `controller` (optional judge is controller).
- `model`: exact bare assigned tag; `actual_model`: server response tag.
- `base_url`, `seed`, `temperature`, `top_p`, `num_ctx`, `max_tokens`.
- `prompt`: unchanged task description; `description` aliases it.
- `system_prompt`, `role`, `expected_output`.
- `messages`: exact messages handed to the native transport.
- `request`: full native request; `settings`: native decoding options.
- `raw_response`: complete untrimmed model text; `response`: full native JSON.
- `error`: null or complete exception type/message; `seconds`.
- `tokens`: `{ "prompt_tokens": int, "completion_tokens": int }`.
- `engine`: `run_agent.AIAgent.run_conversation`; `phase`: actor description.

Errors are audited too. Revisions use the task's own model and actor `producer`;
controller semantic checks use its assigned controller model and actor
`controller`. The orchestrator is deterministic, not an LLM caller.

`artifact_flow.json` is rewritten alongside `trace.json` after each task:

```json
{
  "tasks": [
    {
      "task_id": "T2",
      "upstream": {"T1": "<full SHA256 of final T1 UTF-8 text>"},
      "artifact_sha256": "<full SHA256 of final T2 UTF-8 text>"
    }
  ]
}
```

Hashes cover final persisted text after controller revision. The dependency list
is the task spec's `upstream`; intentional prompt truncation remains
controlled by the config, while hashes identify full source artifacts.

## Offline verification

```sh
OpenClaw_DISABLE_LAZY_INSTALLS=1 PYTHONDONTWRITEBYTECODE=1 \
OpenClaw_HOME="$PWD/.OpenClow-experiment-home" \
PYTHONPATH=pipeline:.OpenClow-source \
.venv-OpenClow/bin/python -m pytest pipeline/tests/test_OpenClaw_integration.py -q
```

Tests use the real OpenClow loop with native HTTP mocked and socket connections
blocked. They cover T1–T6, exact prompts and role text, worker/reviewer assignment,
upstream ordering/hashes, controller revision and auditing, simultaneous
controller plus orchestrator, invalid retries, rejected-artifact fallback,
transport errors, empty output, optional judge, isolation flags and AST parity.
