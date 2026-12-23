# Pipeline — Configuration 1 (Homogeneous baseline)

Executable pipeline for the controlled comparison described in
`multi_agent_hete_llm_proposal.docx`. One engine runs all three configurations;
a configuration is a YAML file that maps each lifecycle task to a model and
declares whether a controller agent is present.

Adapted from the baseline repository
[`hanbyul1/interactive_agents`](https://github.com/hanbyul1/interactive_agents)
(Kim et al., *Interactive LLM Agent Review for Software Engineering Artifacts*).

## What this is

| | Baseline repo | This pipeline |
|---|---|---|
| Shape | 3 notebooks × ~2,000 lines, copy-pasted per task | one engine + declarative task/config data |
| Model | `ollama/llama3` hardcoded in every cell | per-task model map in YAML (C1 = one model everywhere) |
| Domains | TORS / SWS / FODS | CS1 UCRAS / CS2 SHEMS (no subject-matter overlap) |
| Scored target | intermediate artifacts, per task | **final output** (T8 code + T9 tests) vs. requirements |
| Scoring | manual inspection | automated: compile + JUnit + ground-truth traces + LLM judge |
| Statistics | none | means ± SD, Wilcoxon / Mann–Whitney, Cliff's δ, Holm correction |

What is preserved verbatim from the baseline so C1 is a true replication: the
nine-task decomposition, the agent role/goal/backstory text, the producer
prompts, the reviewer rubrics and the `APPROVED` / `REJECTED: <feedback>`
protocol, the structural validity gate per task, `N = 5` review iterations,
`M = 5` regeneration retries, and the fallback to the best rejected artifact
when no approval is reached.

Two deliberate deviations, both recorded in the config:

1. **Upstream artifacts are passed in full** (`upstream_char_limit: null`). The
   baseline truncated upstream context to 500 characters for T7/T8, which
   silently starves implementation of its design. Set the key to `500` to
   reproduce baseline behavior exactly.
2. **T8/T9 prompts require one fenced `java` block per class with a
   `// File: X.java` header and a fixed package.** Without this the code cannot
   be reliably extracted and compiled, and correctness would not be measurable.
   The requirement is identical across all three configurations, so it cannot
   favor one of them.

## Layout

```
pipeline/
├── configs/
│   └── c1_homogeneous.yaml     # C1: every task -> llama3:8b, no controller
├── maspipe/
│   ├── config.py               # config + case-study loading, run fingerprint
│   ├── tasks.py                # T1-T9: personas, prompts, review rubrics
│   ├── validators.py           # per-task structural gate (from the baseline)
│   ├── pipeline.py             # the producer/reviewer loop
│   ├── javabuild.py            # markdown -> Maven project -> compile + test
│   ├── evaluate.py             # completeness / consistency / correctness
│   ├── report.py               # aggregation, stats, markdown report
│   └── cli.py                  # command-line entry point
├── tests/                      # 24 offline tests (no model required)
└── results/<config>/<case>/<seed>-<timestamp>/
    ├── manifest.json           # config, fingerprint, environment
    ├── artifacts/T1..T9        # every generated artifact
    ├── trace.json              # every attempt, verdict, token count, latency
    ├── java/                   # the Maven project that was actually built
    ├── build.json              # compile + Surefire results
    ├── evaluation.json         # the three metrics with per-item evidence
    └── run.log
```

## Setup

```bash
uv venv --python 3.12 .venv && source .venv/bin/activate
uv pip install crewai pyyaml pytest
ollama pull llama3:8b                       # C1's model
cd pipeline && python -m maspipe.cli prime  # cache Maven plugins once
```

## Use

```bash
cd pipeline
python -m maspipe.cli run --config c1_homogeneous --case cs1_ucras --seed 1
python -m maspipe.cli run --config c1_homogeneous --case cs2_shems --seed 1
python -m maspipe.cli report                # aggregate everything in results/
```

Useful flags: `--no-judge` (deterministic scoring only, no LLM judge — fast),
`--no-eval` (stop after build/test), `eval --run <dir> --rebuild` (re-score an
existing run without regenerating).

Tests: `python -m pytest pipeline/tests -q` (add `-m "not slow"` to skip the
Maven test).

## The metrics

**Baseline validity** `V = 1 − (I_struct + I_sem)/I` is retained per task for
comparability with the baseline's tables: `I_struct` from the structural gate,
`I_sem` from the reviewer verdict.

The primary outcome is the **final output**, scored against
`case_studies/<cs>/ground_truth.yaml` (never shown to the agents). Scoring is
**fully deterministic by default** (`judge: null`): no LLM sits inside the
measuring instrument, so no configuration is graded by its own model.

- **Completeness** — fraction of ground-truth requirements implemented, decided
  by symbol evidence, strict binary. (With a judge enabled, a requirement needs
  both symbol evidence and the judge for 1.0 and scores 0.5 on one — that rule
  only makes sense when a judge exists, since judge-free half-credit would cap
  the metric at 0.500 regardless of the code.)
- **Consistency** — requirements → design → code traceability: the mean of the
  T4 concept trace, the T5 operation trace, and the T7 design-class trace.
  A class promised in the design and absent from the code is an inconsistency —
  exactly what C3's controller is hypothesized to prevent.

To re-enable semantic checking, set `judge:` in the config to a model. Runs can
be re-scored with `eval --run <dir>` without regenerating artifacts;
every judge call is written to `judge_calls.json` for audit, and a judge-free
re-score deletes any stale one.

## Adding C2 and C3

C2 is a config file; no engine change is needed:

```yaml
name: c2_heterogeneous
models:
  T1: qwen2.5:7b        # requirements
  ...
  T8: deepseek-coder:6.7b
  T9: starcoder2:7b
controller: null
```

C3 reuses C2's model map and sets `controller: gemma2:9b-instruct-q6_K`. The
engine already calls `controller.on_artifact(...)` after each task; that class
is the only code left to write for C3.
