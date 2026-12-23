# OpenClow experiment setup and protocol

## Scope and architecture

The implementation lives in `pipeline/OpenClawpipe/`, driven by `OpenClaw_experiment.py`; runs go under **`results_OpenClaw/`**. It is isolated from the user’s global OpenClow profile.

Official documentation consulted:
- https://OpenClow-agent.nousresearch.com/docs/developer-guide/programmatic-integration
- https://OpenClow-agent.nousresearch.com/docs/developer-guide/agent-loop
- https://OpenClow-agent.nousresearch.com/docs/guides/local-ollama-setup

The chosen architecture embeds the real `run_agent.AIAgent` core. A fresh OpenClow conversation is used for each producer/reviewer/controller invocation. Experimental control remains in the deterministic six-task driver, not in an unconstrained agent that could invent tasks, tools, models, or handoffs. Task personas, prompts, expected outputs, reviewer rubrics, shape gates, verdict parsing, retries, fallback selection, controller checks, and scoring remain the existing instrument.

The pinned OpenClow constructor enforces a 64K minimum for general tool-calling agents. This frozen, tool-free experiment uses 8192. The integration narrowly suppresses that constructor admission check without editing OpenClow source; the native request still explicitly sends `num_ctx=8192`. Internal integration seams are version-pinned and covered by real-loop tests, not claimed to be stable public APIs.

Tools, memory, SOUL identity, project-context injection, background reviews, compression and provider/model fallback are disabled for experiment calls. This prevents personal context, external tools, or another model from changing the experiment. Separate calls do not share conversation history; task artifacts and existing feedback carry context explicitly.

Ollama-native generation settings must include `num_ctx=8192` without creating a renamed model tag. The OpenClow integration uses a transport adapter into the existing Ollama server while OpenClow executes its actual conversation loop. This is not a direct HTTP runner merely labelled OpenClow. Full model request/response records expose the transport and settings.

### Active protocol (YAML is authoritative)

| Task | Direct input | Artifact filename |
|---|---|---|
| T1 Use Case Modeling | System-description section | `T1_use_case_model.md` |
| T2 Use Case Specification | T1 | `T2_use_case_spec.md` |
| T3 Domain Modeling | T2 | `T3_domain_model.md` |
| T4 Design Modeling | T3 | `T4_design_model.md` |
| T5 Java Implementation | T4 + existing package metadata | `T5_implementation.md` |
| T6 JUnit 5 Testing | T5 + existing package metadata | `T6_tests.md` |

Only these six tasks execute. T4 mentions T2 operations in its prompt but directly receives only T3, Adding T2 would change the active protocol.

| Task | C1 | C2 | C3 | C4 |
|---|---|---|---|---|
| T1 | `llama3:8b` | `granite3.3:8b` | `granite3.3:8b` | `llama3:8b` |
| T2 | `llama3:8b` | `granite3.3:8b` | `granite3.3:8b` | `llama3:8b` |
| T3 | `llama3:8b` | `mistral:7b` | `mistral:7b` | `llama3:8b` |
| T4 | `llama3:8b` | `mistral:7b` | `mistral:7b` | `llama3:8b` |
| T5 | `llama3:8b` | `deepseek-coder:6.7b` | `deepseek-coder:6.7b` | `llama3:8b` |
| T6 | `llama3:8b` | `qwen2.5-coder:7b-instruct-q4_K_M` | `qwen2.5-coder:7b-instruct-q4_K_M` | `llama3:8b` |
| Controller | Disabled | Disabled | `gemma2:9b-instruct-q6_K` | `llama3:8b` |

Producer and reviewer use the same model in each task. Configurations are read from `pipeline/configs/` without alteration. Case studies are `cs1_ucras`, `cs2_shems`, and `cs4_ckms`. Their ground-truth grading anchors stay hidden from model prompts except for the existing Java package field.

Common worker parameters: seed 1 (the canonical single-run and batch runners deliberately reject other seeds), temperature 0.0, top_p 1.0, num_ctx 8192, max_tokens 4096; five reviewer iterations, five regeneration attempts per iteration, full direct-upstream artifacts. There is no evaluator LLM (`judge: null`).

### Controller behavior

C1/C2 are sequential without controller or orchestrator. C3/C4 have **both** the semantic/deterministic consistency controller and the deterministic handoff orchestrator:
1. The producer generates and reviewer approves or rejects using existing limits and fallback.
2. The consistency controller checks the resulting artifact, including rejected fallback, against direct predecessors. It may request up to two revisions from the original task producer; it never writes an artifact itself.
3. Those revisions are not re-reviewed, as in the existing code; original review approval is not independent evidence of the revised output's correctness.
4. The orchestrator validates handoff contracts. Its additional revision loop is unimplemented. `fail_fast: false` means contract failures advance with recorded warnings.

Controller semantic inputs retain their 6,000-character predecessor and 8,000-character current-artifact limits; controller revision prompts retain the existing 8,000-character current-artifact limit. The worker's normal upstream chain is not truncated.

## Installation and isolation

The experiment carries unmodified official OpenClow source in `.OpenClow-source/`, pinned to commit `439334127f012e1ee0685acd5dba288e459af0ec`. Provenance is in `OpenClaw_source.json`. Python dependencies are pinned in `requirements-OpenClow.lock.txt`; the dedicated environment is `.venv-OpenClow/` (Python 3.14). Java 17+ and Maven are required for build/test evidence.

```bash
cd "/Users/obiedaananbeh/Documents/PhD Work/OpenClow-Multi-Agent-Review/controlleragent"
bash setup_OpenClaw.sh
```

To restore the vendored source if it is missing, fetch the exact commit from the official repository into a separate checkout and extract `git archive 439334127f012e1ee0685acd5dba288e459af0ec` into `.OpenClow-source/`. Do not update the source silently: the experiment records its version.

The run wrapper sets its own `OpenClaw_HOME` and explicit import paths. It does **not** modify `~/.OpenClow/config.yaml`, another profile, or the desktop's provider/model. Existing OpenClow installation is not required after copying this self-contained experiment and installing its dependencies.

## Ollama (existing server only)

```bash
export OLLAMA_HOST=127.0.0.1:11439
curl --fail http://127.0.0.1:11439/api/tags
bash run_OpenClaw.sh preflight
```

Required exact tags:
- `llama3:8b`
- `granite3.3:8b`
- `mistral:7b`
- `deepseek-coder:6.7b`
- `qwen2.5-coder:7b-instruct-q4_K_M`
- `gemma2:9b-instruct-q6_K`

Preflight checks the union required by C1–C4, not just the chosen pilot. There is no automatic server startup, model pull, model creation, tag replacement, or alternate port. The default-port examples in official docs are deliberately not used.

## Single run and validation

```bash
bash run_OpenClaw.sh run --config c1_homogeneous --case cs1_ucras --seed 1
bash run_OpenClaw.sh validate --run results_OpenClaw/c1_homogeneous/cs1_ucras/<run-directory>
```

Each run gets a new seed/timestamp directory; previous attempts remain intact. Results retain `artifacts/`, `manifest.json`, `trace.json`, `run.log`, `java/`, `build.json`, and `evaluation.json`, with additional raw model-call, dependency-hash, status and validation evidence. Controller configurations also retain their ledger and handoff report.

Validation distinguishes execution integrity from output quality. Completeness/consistency are rechecked from actual artifacts using unchanged evaluation predicates. Reviewer rejection, fallback use, warnings, compilation errors or failed software acceptance checks are not silently tuned away. Missing tasks, missing reviewer evidence, model/parameter drift, broken artifact flow, malformed or missing evaluation, and partial/interrupted execution must not qualify for resume skipping.

## Full experiment and resume (approval required)

```bash
# Inspect the exact canonical cell order without generation:
bash run_all_experiments.sh --dry-run

# Only after approving the successful pilot:
bash run_all_experiments.sh

# Resume the batch:
bash run_all_experiments.sh --resume
```

The batch runs C1–C4 × {CS1, CS2, CS4} sequentially with seed 1. It fails clearly at a failed cell and retains logs. Resume skips only cells whose current content passes completion validation under the same protocol and seed. Failed/partial cells rerun from T1 into a new directory. It does not splice partial task artifacts into a supposedly fresh run or mistake the existence of `evaluation.json` for completion.

## Testing

Check `/api/tags` before tests, then run the experiment's OpenClow suites with the isolated environment:

```bash
export OLLAMA_HOST=127.0.0.1:11439
curl --fail http://127.0.0.1:11439/api/tags
export OpenClaw_HOME="$PWD/.OpenClow-experiment-home"
export OpenClaw_DISABLE_LAZY_INSTALLS=1 PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH="$PWD/pipeline:$PWD/.OpenClow-source"
.venv-OpenClow/bin/python -m pytest pipeline/tests/test_OpenClaw*.py -q
```

Tests use deterministic transport fixtures where model inference is not the behavior under test. Those fixtures are not pilot output; the pilot must invoke installed models through the real OpenClow core.

## Verified pilot

The final C1 × CS1 pilot is `results_OpenClaw/c1_homogeneous/cs1_ucras/seed1-20261005-162759-041871/`. All T1–T6 completed, twelve raw calls confirmed `llama3:8b` for producer and reviewer, and controller/orchestrator were disabled. Content/protocol/hash validation passed. Compilation passed; all 17 generated tests passed, but 5 of 7 fixed independent acceptance checks failed. Completeness was 0.3529 and consistency 0.5741.

The final OpenClow suite passed **71 tests**. Setup installation and shell syntax were exercised successfully. Full evidence and quality limitations are in `verification_OpenClaw/OpenClaw_VERIFICATION.md` and `verification_OpenClaw/pilot_verification.json`.

The earlier C1/CS1 pilot remains intact, but predates restoration of environment metadata and has an older protocol fingerprint; resume must not adopt it under the final protocol. The full 16-cell batch subsequently completed; see `verification_OpenClaw/FULL_BATCH_RESULTS.md` for measured results. Resume skips only validated current-protocol cells.

## Interpretation limits

The completeness metric uses requirement-symbol presence; consistency uses concept, operation and design-class presence in final production code. They are not proofs of behavior, security, or compilation. Maven compilation, generated JUnit results and fixed independent acceptance results are separate observed evidence.
