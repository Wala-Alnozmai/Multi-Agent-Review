# OpenClow experiment pipeline

`OpenClawpipe/` implements the six-task producer/reviewer workflow, consistency controller, deterministic handoff orchestrator, Java build and evaluation. YAML files in `configs/` define C1–C4 model assignments and controller settings.

## Layout

- `configs/`: configuration and model maps.
- `OpenClawpipe/`: configuration, T1–T6 task registry, validators, pipeline, controller, contracts, runtime, Java build, evaluation and reporting.
- `tests/test_OpenClaw*.py`: OpenClow verification suites.
- `../results_OpenClaw/`: artifacts, manifests, traces, raw model calls, dependency hashes, Maven projects, build/evaluation records and completion validation.

Only T1–T6 execute: use-case model, use-case specifications, domain model, design model, Java implementation and JUnit 5 tests. Workers receive full direct-upstream artifacts. Ground-truth grading anchors remain hidden from prompts except for Java package metadata.

## Use from the project root

```bash
bash setup_OpenClaw.sh
export OLLAMA_HOST=127.0.0.1:11439
bash run_OpenClaw.sh preflight
bash run_OpenClaw.sh run --config c1_homogeneous --case cs1_ucras --seed 1
bash run_all_experiments.sh --dry-run
bash run_all_experiments.sh --resume
```

Read [setup and protocol](../OpenClaw_MIGRATION.md) for exact tags, isolation, tests, validation and resume rules; see [package documentation](OpenClawpipe/README.md) for APIs and auditing.

## Metrics and results

Active configurations score deterministically (`judge: null`). Completeness measures requirement-symbol evidence in production code. Consistency tracks domain concepts, operations and design classes into production code. Neither proves behavioral correctness; compilation, generated tests and independent acceptance checks are reported separately.

See [full batch results](../verification_OpenClaw/FULL_BATCH_RESULTS.md) for the completed experiment and its quality limitations.
