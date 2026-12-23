# Evaluation of Multi-Agent Configurations for Consistency and Completeness in Software Development: An Empirical Study

Replication package


---

## Overview

Multi-agent pipelines of large language models (LLMs) translate natural-language system descriptions into code across sequential lifecycle phases, but artifacts can drift between phases and requirements can be lost. This empirical study evaluates four configurations arranged in a 2 × 2 design that crosses **task-level model heterogeneity** with a **consistency-checking controller** inside a six-task producer–reviewer pipeline, using only locally served open-weight models (6.7B–9B parameters) and deterministic, judge-free scoring.

![Overview of the four multi-agent configurations arranged as a 2 × 2 design](figures/overview.jpg)

*Overview of the four configurations (C1–C4): homogeneous model assignment on the left (C1, C4) and heterogeneous assignment on the right (C2, C3), without a controller in the top row and with a controller in the bottom row.*

### Research Questions

- **RQ1:** Which of the evaluated multi-agent configurations is most effective in terms of software development consistency and completeness?
- **RQ2:** What mechanisms may explain the observed differences in consistency and completeness among the evaluated multi-agent configurations?

---

## Study Design

### Six-Task Pipeline

Each task is executed by a producer agent and reviewed by a reviewer agent sharing the same model. Each task receives the system description and the complete final artifact of its immediate predecessor.

| ID | Phase | Task | Output Artifact |
|---|---|---|---|
| T1 | Requirements | Use-case modeling | Atomic FR/NFR list, actors, use cases, use-case diagram |
| T2 | Requirements | Use-case specification | Specification per use case; derived system operations |
| T3 | Analysis | Domain modeling | Conceptual classes, attributes, associations, multiplicities |
| T4 | Design | Design modeling | Sequence diagrams and implementation-oriented design classes |
| T5 | Implementation | Java implementation | Java classes realizing the design |
| T6 | Testing | JUnit 5 testing | Unit, integration, and system tests for T5 |

### Configurations (2 × 2)

| Phase (Tasks) | C1: Homogeneous | C2: Heterogeneous | C3: Heterogeneous + Controller | C4: Homogeneous + Controller |
|---|---|---|---|---|
| Requirements (T1–T2) | Llama 3 8B | Granite 3.3 8B | Granite 3.3 8B | Llama 3 8B |
| Analysis / Design (T3–T4) | Llama 3 8B | Mistral 7B | Mistral 7B | Llama 3 8B |
| Implementation (T5) | Llama 3 8B | DeepSeek-Coder 6.7B | DeepSeek-Coder 6.7B | Llama 3 8B |
| Testing (T6) | Llama 3 8B | Qwen2.5-Coder 7B | Qwen2.5-Coder 7B | Llama 3 8B |
| Controller | — | — | Gemma 2 9B | Llama 3 8B |

### Model Checkpoints & Decoding

All models were served locally via **Ollama 0.40.21** with identical decoding settings: `temperature = 0.0`, `top_p = 1.0`, context window `8,192` tokens, max generated tokens `4,096`, and `seed = 1`. Structural validation allows up to `M = 5` regenerations; producer–reviewer loops allow up to `N = 5` rounds; the controller allows up to `2` revision rounds per task.

| Model | Ollama Tag | Identifier | Role |
|---|---|---|---|
| Llama 3 8B Instruct | `llama3:8b` | `365c0bd3c000` | T1–T6 in C1, C4; controller in C4 |
| Granite 3.3 8B | `granite3.3:8b` | `fd429f23b909` | T1–T2 in C2, C3 |
| Mistral 7B | `mistral:7b` | `6577803aa9a0` | T3–T4 in C2, C3 |
| DeepSeek-Coder 6.7B | `deepseek-coder:6.7b` | `ce298d984115` | T5 in C2, C3 |
| Qwen2.5-Coder 7B Instruct | `qwen2.5-coder:7b` | `dae161e27b0e` | T6 in C2, C3 |
| Gemma 2 9B Instruct | `gemma2:9b` | `ff02c3702f32` | Controller in C3 |

### Case Studies

Ground-truth files are hidden from all generation agents and loaded only during final deterministic scoring.

| ID | Domain | Actors | Requirements | Concepts | Operations | Invariants |
|---|---|---|---|---|---|---|
| UCRAS | Course registration and advising | 3 | 17 | 8 | 9 | 5 |
| SHEMS | Smart home energy management | 3 | 16 | 10 | 9 | 6 |
| CKMS | Cryptographic key management | 3 | 17 | 8 | 9 | 5 |

### Metrics

Both metrics evaluate comment-free production Java extracted from T5 (`Ŝ`); test files are excluded and no LLM judge is used.

- **Completeness:** Fraction of ground-truth requirements whose required symbol groups have at least one identifier-aware match in `Ŝ`.
- **Consistency:** Mean of three traces: $\text{Consistency} = \frac{1}{3}(\tau_c + \tau_o + \tau_d)$, where $\tau_c$ is the ground-truth domain concept trace, $\tau_o$ is the ground-truth system operation trace, and $\tau_d$ is the trace of T4 design classes into `Ŝ`.

Both metrics measure **identifier-based preservation**, not functional or behavioral correctness.

---

## Key Results

### Configuration Performance (Table 7)

Means (and standard deviations) over the three case studies per runtime and pooled over six runtime-case blocks ($n = 6$):

| Config. | OpenClaw Compl. | OpenClaw Consist. | CrewAI Compl. | CrewAI Consist. | Pooled Compl. | Pooled Consist. |
|---|---|---|---|---|---|---|
| C1 Homog. | .320 (.130) | .517 (.111) | .303 (.166) | .576 (.003) | .311 (.134) | .546 (.077) |
| C2 Heterog. | .380 (.108) | .580 (.070) | **.420** (.119) | .642 (.125) | **.400** (.104) | .611 (.097) |
| C3 Heterog.+ctrl | **.440** (.108) | **.627** (.057) | .337 (.130) | .447 (.266) | .389 (.121) | .537 (.198) |
| C4 Homog.+ctrl | .363 (.190) | .620 (.090) | .363 (.119) | **.648** (.098) | .363 (.142) | **.634** (.085) |

### Main Findings

- **No single configuration dominated:** Pooled across runtimes and case studies, **C2** achieved the highest mean completeness (.400; 40/100 requirement instances) and **C4** achieved the highest mean consistency (.634). Baseline **C1** had the lowest completeness (.311; 31/100).
- **Single interventions vs. baseline (descriptive):** Relative to C1, C2 had +8.9 percentage points higher mean completeness (4/6 pairs, 1 tie) and +6.5 points higher mean consistency (5/6 pairs). C4 had +8.8 points higher mean consistency and +5.2 points higher mean completeness than C1.
- **Combining interventions was unstable:** Adding the controller to the heterogeneous team (`C3 − C2`) yielded higher mean consistency in OpenClaw (+4.7 points) but lower in CrewAI (−19.4 points), largely driven by the CrewAI SHEMS run (completeness .19, consistency .14).
- **Exploratory statistics:** No difference was statistically significant (Friedman tests: completeness $\chi^2 = 2.25, p = 0.52$; consistency $\chi^2 = 3.00, p = 0.39$). All rankings are descriptive and metric-specific.
- **Completeness vs. buildability:** In CrewAI, production code compiled in **3/3** runs of C1, compared to **1/3** runs for each of C2, C3, and C4.
- **RQ2 mechanisms (CrewAI traces):**
  1. Reviewer verdicts varied sharply by model (Llama 3 8B approved 36/36 first drafts; DeepSeek-Coder 6.7B never approved T5).
  2. Richer heterogeneous designs increased concept/operation traces while shrinking $\tau_d$.
  3. Gemma 2 9B intervened roughly twice as often as Llama 3 8B (33 vs. 6 semantic findings; 23 vs. 11 forced revisions).
  4. Unreviewed controller-driven revisions deleted valid content, acted on unsupported findings, and imported off-domain prompt examples (`Student`, `Course`, `Registration`). A retrospective single-AI-agent audit with programmatic checks classified 20 of 25 distinct semantic findings (80%) as incorrect.
  5. Responses diverged at T1 before any controller acted, confounding `C3 − C2`.

---

## Repository Structure

```text
Multi-Agent-Review/
├── OpenClaw/                     # Primary orchestration runtime (prompt-driven)
│   ├── OpenClaw_experiment.py    # Experiment runner
│   ├── OpenClaw_MIGRATION.md     # Setup, model matrix, and protocol notes
│   ├── case_studies/             # Case study inputs and ground truth
│   ├── pipeline/                 # Pipeline package and audit schemas
│   ├── results_OpenClow/         # Run outputs
│   ├── verification_OpenClow/    # Verification and batch results
│   ├── run_OpenClaw.sh           # Single-run CLI wrapper
│   ├── run_all_experiments.sh    # Full batch runner
│   └── setup_OpenClaw.sh         # Environment setup script
├── crewai/                       # Replication runtime (CrewAI 1.15, full call logs)
│   ├── crewai_experiment.py      # Experiment runner
│   ├── tasks_6step.py            # Six-task pipeline definitions
│   ├── case_studies/             # Case study inputs and ground truth
│   ├── pipeline/                 # Pipeline modules
│   ├── results_crewai/           # Run outputs
│   ├── logs_crewai/              # Complete call logs
│   ├── analysis_controller_audit/    # Retrospective semantic-finding audit
│   ├── analysis_controller_effect/   # Task-level controller loss analysis
│   ├── verification_crewai/      # Verification outputs
│   ├── CREWAI_FAIRNESS_FIX.md    # Fairness fix notes (FAIRNESS_FIX.diff)
│   ├── run_all_experiments.sh    # Full batch runner
│   └── setup_crewai.sh           # Environment setup script
├── OpenClaw -Propmt.docx         # Master orchestration prompt for OpenClaw
├── figures/
│   └── overview.jpg              # Overview figure of the four configurations (C1–C4)
├── LICENSE                       # Repository license
└── README.md                     # This file
```

See the runtime-specific documentation in [OpenClaw/README.md](OpenClaw/README.md) and [crewai/README.md](crewai/README.md) for detailed setup and execution instructions.

---

## Quick Start

### OpenClaw

```bash
cd OpenClaw
bash setup_OpenClaw.sh
export OLLAMA_HOST=127.0.0.1:11439
bash run_OpenClaw.sh preflight
bash run_OpenClaw.sh run --config c1_homogeneous --case cs1_ucras --seed 1
bash run_all_experiments.sh --resume
```

### CrewAI

```bash
cd crewai
bash setup_crewai.sh
export OLLAMA_HOST=127.0.0.1:11439
bash run_all_experiments.sh
```

---

## Citation

If you use this replication package or build on these findings, please cite:

```bibtex
@article{alnozami2026multiagent,
  title   = {Evaluation of Multi-Agent Configurations for Consistency and Completeness in Software Development: An Empirical Study},
  author  = {Alnozami, Wala and Ananbeh, Obieda and Kim, Dae-Kyoo},
  journal = {},
  year    = {2026},
  note    = {Submitted December 22, 2026}
}
```

## License

This repository is distributed under the terms of the [LICENSE](LICENSE) file.
