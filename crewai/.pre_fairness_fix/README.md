# Multi-Agent Review New Experiment

This experiment extends the original study by adding:

1. **Configuration C4 — Homogeneous + Controller**: Uses the same model (Llama 3 8B) for all tasks T1-T6, with a Gemma 2 9B controller
2. **Six-task UML-to-Java pipeline**: Requirements Analysis (T1-T2), Analysis (T3), Design (T4), Implementation (T5), and Testing (T6)
3. **All four case studies**: CS1 (UCRAS), CS2 (SHEMS), CS3 (PLLRS), CS4 (CKMS)

## Task Pipeline

| ID | Phase | Task | Main Purpose | Direct Input |
|---|---|---|---|---|
| T1 | Requirements Analysis | Use Case Modeling | Extract atomic FR/NFR, identify actors and use cases with UML use-case diagram | System description |
| T2 | Requirements Analysis | Use Case Specification | Detailed specifications for every use case, derive system operations | T1 use-case model |
| T3 | Analysis | Domain Modeling | Identify domain classes, attributes, associations, multiplicities | T2 use-case specifications |
| T4 | Design | Design Modeling | Model object lifelines, method calls, transform to implementation-oriented classes | T3 domain model |
| T5 | Implementation | Java Implementation | Generate complete Java classes implementing design, interactions, method logic | T4 design artifacts |
| T6 | Testing | JUnit 5 Testing | Generate compilable unit, integration, system tests | T5 Java implementation |

## Experimental Conditions

### C4 — Homogeneous + Controller

- **Producer/Reviewer**: Llama 3 8B for all tasks (T1-T6)
- **Controller**: Gemma 2 9B Instruct
- **Settings**: temperature=0.0, top_p=1.0, num_ctx=8192, max_tokens=4096
- **Review limits**: N=5 iterations, M=5 retries
- **Judge**: None (deterministic scoring)

## Case Studies

1. **CS1 — University Course Registration & Advising System (UCRAS)**
2. **CS2 — Smart Home Energy Management System (SHEMS)**
3. **CS3 — Public Library Lending and Reservation System (PLLRS)**
4. **CS4 — Cryptographic Key Management System (CKMS)**

## Running the Experiment

```bash
cd /Users/obiedaananbeh/Documents/PhD\ Work/Multi-Agent/Multi-agent-review-newExperiment

# Run C4 on CS1
python -m maspipe.cli run --config c4_homogeneous_controller --case cs1_ucras --seed 1

# Run C4 on CS2
python -m maspipe.cli run --config c4_homogeneous_controller --case cs2_shems --seed 1

# Run C4 on CS3
python -m maspipe.cli run --config c4_homogeneous_controller --case cs3_pllrs --seed 1

# Run C4 on CS4
python -m maspipe.cli run --config c4_homogeneous_controller --case cs4_ckms --seed 1
```

## Controller Role

The Gemma 2 9B controller:
- Runs after reviewer approval
- Performs deterministic traceability and structural checks
- Uses Gemma 2 for cross-phase semantic checks
- Returns findings to the original producer
- Allows up to 2 controller-requested revisions
- Never writes or replaces artifacts itself

## Evaluation Metrics

- **Completeness**: Requirements with symbol evidence ÷ total requirements
- **Consistency**: Traceability (concepts, operations, design classes) survival into code

## Ollama Configuration

Ensure Ollama is accessible at the configured endpoint:

```bash
export OLLAMA_HOST=127.0.0.1:11439
ollama list
```

Required models:
- llama3:8b
- gemma2:9b-instruct-q6_K
