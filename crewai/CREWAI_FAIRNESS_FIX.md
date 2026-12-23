# CrewAI version — fairness alignment with `controlleragent-hermes`

Date: 2026-10-06. Exact code changes: `FAIRNESS_FIX.diff`. Pre-fix copies: `.pre_fairness_fix/`.

## Result
For identical inputs, the CrewAI version now sends **byte-identical model requests** to the
Hermes version: the same model tag, messages, options and endpoint. CrewAI still runs the
orchestration (`Agent`, `Task`, `Crew.kickoff()`, the executor loop and the
producer/reviewer/controller/orchestrator code).

Evidence:
- Offline replay test (`test_crewai_sends_byte_identical_requests_to_hermes`) for C1–C4 × CS1 against the recorded Hermes runs.
  - Every request matches the Hermes request, in the same order and count.
  - All six final artifacts are identical.
- Live run C1 × CS1 on 127.0.0.1:11439.
  - All 12/12 requests and 12/12 responses match the Hermes run.
  - All 6 artifacts are identical.
  - Completeness 0.3529 and consistency 0.5741, the same as Hermes.

## Unchanged
C1–C4 YAML model assignments, T1–T6 prompts/personas/expected outputs, reviewer rubrics
and verdict parser, 5 review rounds × 5 regeneration attempts, fallback selection,
controller and orchestrator logic, case studies, evaluator and Java build.

## Fixes
| # | Problem | Fix |
|---|---|---|
| 1 | CrewAI's own prompt wrapper (role-play system prompt, `Thought:`/`Final Answer:` format, "Current Task:"). | `maspipe/native_llm.py` (`OllamaNativeLLM`, a CrewAI `BaseLLM`). It sends the Hermes two-message format built from the same Agent/Task fields: system `"{role}\nGoal: {goal}\nBackstory: {backstory}"`, user `"{description}\n\nExpected output:\n{expected_output}"`. |
| 2 | OpenAI-compatible `/v1/chat/completions` transport. | Native `POST /api/chat`, `stream: false`, as in Hermes. |
| 3 | 8K context via derived `-ctx8k` tags. | Bare model tags with `num_ctx: 8192` in the request options. No derived tags are used. |
| 4 | Option set. | `options = {temperature, top_p, seed, num_ctx, num_predict}`, identical to Hermes. No stop words, no tools. |
| 5 | CrewAI task retries on exceptions (default `max_retry_limit=2`). | `max_retry_limit=0` (one attempt per call, as in Hermes). |
| 6 | Controller omitted the configured `max_tokens`. | Applied (4096), as in Hermes. |
| 7 | `ollama` CLI used without `OLLAMA_HOST` (the Oct-5 HTTP 404s). | All checks go to the configured endpoint. The runner pins `OLLAMA_HOST=127.0.0.1:11439`. |
| 8 | Missing environment (`../../.venv`). | `.venv-crewai` (Python 3.12, CrewAI 1.15.23), `requirements-crewai.lock.txt`, `setup_crewai.sh`. |
| 9 | No `pipefail`; failed runs reported as completed. | `run_crewai.sh` and `run_all_experiments.sh` use `set -euo pipefail` and per-run validation. The old scripts delegate to them. |
| 10 | No record of what was sent to the models. | `maspipe/call_audit.py` writes `model_calls.jsonl` (request, response, status, task, actor, invocation). It refuses any non-11439 request. |
| 11 | No completion check or resume. | `crewai_experiment.py validate` checks: T1–T6 in order; every call HTTP 200 to `/api/chat` with the configured model and options; Hermes-format messages; producer and reviewer on the same task model; controller calls only in C3/C4; upstream artifacts present in downstream inputs; build and evaluation files. A valid run gets `COMPLETE.json`. It also warns if CrewAI ever makes more than one HTTP call per invocation. |
| 12 | Stale C2 assertion in `test_pipeline.py`. | Updated to the active YAML. |

## Only remaining difference
The orchestration runtime itself: CrewAI's `Crew`/executor versus Hermes's `AIAgent.run_conversation()`.

**Consequence:** with temperature 0 and seed 1 on the same server, both versions produce identical
outputs, as the live C1 × CS1 run shows. A CrewAI-vs-Hermes comparison therefore measures only
orchestration-level divergences, such as output parsing edge cases or retries. With this setup, those
are expected to be none or very rare.

## Commands
```bash
./setup_crewai.sh                         # once
./run_crewai.sh preflight                 # all base models served on 11439
./run_crewai.sh run --config c1_homogeneous --case cs1_ucras --seed 1
./run_all_experiments.sh --dry-run        # 12 cells
./run_all_experiments.sh --resume         # sequential; skips only validated cells
.venv-crewai/bin/python -I -m pytest pipeline/tests -q
```
Outputs: `results_crewai/<config>/<case>/seed1-<timestamp>/`; logs: `logs_crewai/`.
