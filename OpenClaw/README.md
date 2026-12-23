# OpenClow Multi-Agent Review Experiment

A six-task UML-to-Java experiment using the real OpenClow agent loop and the existing Ollama server on port 11439.

## Protocol

T1 Use Case Modeling → T2 Use Case Specification → T3 Domain Modeling → T4 Design Modeling → T5 Java Implementation → T6 JUnit 5 Testing. Each task receives its direct predecessor; T1 receives the system description.

Configurations C1–C4 cover homogeneous and heterogeneous producer/reviewer models, with and without a consistency controller. Cases: CS1 UCRAS, CS2 SHEMS and CS4 CKMS.

Worker settings: seed 1, temperature 0.0, top_p 1.0, num_ctx 8192, max_tokens 4096; five reviewer iterations and five regeneration attempts per iteration. There is no evaluator LLM. C3/C4 controllers may request up to two revisions from the original producer and never write artifacts themselves.

## Setup and execution

```bash
cd "/Users/obiedaananbeh/Documents/PhD Work/OpenClow-Multi-Agent-Review/controlleragent"
bash setup_OpenClaw.sh
export OLLAMA_HOST=127.0.0.1:11439
bash run_OpenClaw.sh preflight
bash run_OpenClaw.sh run --config c1_homogeneous --case cs1_ucras --seed 1
bash run_all_experiments.sh --dry-run
bash run_all_experiments.sh --resume
```

Use the isolated `.venv-OpenClow/` environment and pinned `.OpenClow-source/`. Preflight checks exact configured model tags without starting a server or creating models. Outputs live in `results_OpenClaw/`; resume skips only content-validated complete cells under the current protocol.

## Documentation and evidence

- [Setup and protocol](OpenClaw_MIGRATION.md): exact model matrix, isolation, validation and commands.
- [Package guide](pipeline/OpenClawpipe/README.md): APIs, runtime and audit schemas.
- [Pilot verification](verification_OpenClaw/OpenClaw_VERIFICATION.md): measured quality and automated test evidence.
- [Full batch results](verification_OpenClaw/FULL_BATCH_RESULTS.md): completed 12-cell batch and quality limitations.

Completeness and consistency measure symbol/trace presence, not behavioral correctness. Compilation, generated JUnit tests and independent acceptance checks are separate measured evidence.
