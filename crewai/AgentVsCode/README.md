# Multi-Agent Software Engineering Pipeline - VS Code Agents

VS Code agent definitions for the heterogeneous multi-agent software engineering pipeline. This collection implements four experimental configurations comparing homogeneous vs. heterogeneous model assignment with and without controller orchestration.

## Overview

This pipeline transforms system descriptions into complete Java implementations through six sequential tasks:

1. **T1** - Requirements Analysis & Use Case Modeling
2. **T2** - Use Case Specification  
3. **T3** - Domain Modeling
4. **T4** - Design Modeling
5. **T5** - Java Implementation
6. **T6** - JUnit 5 Testing

Each task uses a specialized producer-reviewer agent pair. Configurations C3 and C4 add a controller agent for autonomous orchestration.

## Configurations

### C1 - Homogeneous (Baseline)

**12 agents** | No controller

- All tasks: `llama3:8b` (ID: 365c0bd3c000)
- Manual coordination by user
- Replicates baseline comparison paper setup

### C2 - Heterogeneous  

**12 agents** | No controller

- T1-T3: `qwen2.5:7b` (ID: 845dbda0ea48) - Requirements/analysis
- T4: `mistral:7b` (ID: 6577803aa9a0) - Design
- T5: `deepseek-coder:6.7b` (ID: ce298d984115) - Implementation
- T6: `starcoder2:7b` (ID: 1550ab21b10d) - Testing
- Manual coordination by user

### C3 - Heterogeneous + Controller

**13 agents** | Autonomous orchestration

- Task agents: Same as C2
- Controller: `gemma2:9b-instruct-q6_K` (ID: 3827bab50424)
- Controller coordinates all producer-reviewer handoffs
- Enforces cross-task consistency

### C4 - Homogeneous + Controller

**13 agents** | Autonomous orchestration

- All tasks: `llama3:8b` (ID: 365c0bd3c000)
- Controller: `llama3:8b` (ID: 365c0bd3c000)
- Controller coordinates all producer-reviewer handoffs
- Enforces cross-task consistency

## Directory Structure

```
AgentVsCode/
├── c1/                           # Homogeneous configuration
│   ├── t1-producer.agent.md
│   ├── t1-reviewer.agent.md
│   ├── t2-producer.agent.md
│   ├── t2-reviewer.agent.md
│   ├── t3-producer.agent.md
│   ├── t3-reviewer.agent.md
│   ├── t4-producer.agent.md
│   ├── t4-reviewer.agent.md
│   ├── t5-producer.agent.md
│   ├── t5-reviewer.agent.md
│   ├── t6-producer.agent.md
│   └── t6-reviewer.agent.md
├── c2/                           # Heterogeneous configuration
│   └── [same 12 agent files]
├── c3/                           # Heterogeneous + Controller
│   ├── [same 12 agent files]
│   └── controller.agent.md
├── c4/                           # Homogeneous + Controller
│   ├── [same 12 agent files]
│   └── controller.agent.md
└── README.md                     # This file
```

**Total**: 50 agents + 1 README = 51 files

## Installation

### Prerequisites

1. **VS Code Insiders** (required for custom agent support)
2. **Ollama** running locally at `127.0.0.1:11439`
3. Required models pulled via `ollama pull`:
   - `llama3:8b`
   - `qwen2.5:7b`
   - `mistral:7b`
   - `deepseek-coder:6.7b`
   - `starcoder2:7b`
   - `gemma2:9b-instruct-q6_K`

### Enable Custom Agents

Add to VS Code settings (`settings.json`):

```json
{
  "github.copilot.chat.useCustomAgentInSubagent": true,
  "github.copilot.chat.experimental.memory": true
}
```

### Install Agents

**Option 1: VS Code Command Palette**

1. Open Command Palette (`Cmd+Shift+P` / `Ctrl+Shift+P`)
2. Run: `Chat: Install Agent from File`
3. Navigate to desired `.agent.md` file
4. Repeat for each agent in your chosen configuration

**Option 2: Direct URL (macOS/Linux)**

```bash
# Install all C1 agents
for file in c1/*.agent.md; do
  open "vscode-insiders:chat-agent/install?url=file://$(pwd)/$file"
done

# Install all C3 agents (including controller)
for file in c3/*.agent.md; do
  open "vscode-insiders:chat-agent/install?url=file://$(pwd)/$file"
done
```

## Usage

### Manual Workflow (C1, C2)

User coordinates each handoff:

```
1. @c1-t1-producer [provide system description]
2. @c1-t1-reviewer [pass T1 output]
3. If approved → @c1-t2-producer [pass T1 output]
   If revision → @c1-t1-producer [pass feedback]
4. Continue through T2-T6
```

**Pros**: Full visibility into each step  
**Cons**: Tedious, requires 12+ manual handoffs

### Autonomous Workflow (C3, C4)

Controller orchestrates the entire pipeline:

```
@c3-controller run LibrarySystem
[provide system description when prompted]
```

Controller autonomously:
- Delegates to each producer
- Coordinates with each reviewer
- Manages revision rounds (max 5 per task)
- Enforces consistency checks (max 2 interventions per task)
- Reports progress after each task
- Delivers final summary

**Pros**: Hands-off execution, consistency enforcement  
**Cons**: Less visibility into intermediate steps

## Model Requirements

### Memory Considerations

**Heterogeneous configs (C2, C3)** cycle through five 7-9B models. On systems with <32GB RAM, configure Ollama to unload models aggressively:

```bash
launchctl setenv OLLAMA_MAX_LOADED_MODELS 1
launchctl setenv OLLAMA_KEEP_ALIVE 30s
# Then restart Ollama
```

Without this, multiple models stay resident, exhaust swap, and trigger OOM kills.

### Verification

Check all required models are available:

```bash
ollama list
```

Ensure exact tags match:
- `llama3:8b` (not `llama3.2:8b` or other variants)
- `qwen2.5:7b`
- `mistral:7b`
- `deepseek-coder:6.7b`
- `starcoder2:7b`
- `gemma2:9b-instruct-q6_K`

Model IDs in agent files are informational; Ollama resolves by name.

## Agent Specifications

### Producer Agents

- **Role**: Generate task artifacts
- **Input**: Upstream task output (or system description for T1)
- **Output**: Task-specific deliverables
- **Rules**:
  - Follow UML syntax where applicable
  - Ensure traceability to input
  - Maximum 5 revision rounds
- **Temperature**: 0.0 (deterministic)

### Reviewer Agents

- **Role**: Validate producer artifacts
- **Input**: Producer output
- **Output**: APPROVE or REQUEST_REVISION
- **Rules**:
  - Cite specific issues or confirmations
  - Provide actionable feedback for revisions
  - Maximum 5 revision rounds
  - Escalate after 3 failed rounds
- **Temperature**: 0.0 (deterministic)

### Controller Agents (C3, C4 only)

- **Role**: Orchestrate T1→T6 pipeline
- **Responsibilities**:
  - Coordinate 12 producer-reviewer handoffs
  - Enforce maximum revision limits (5 per task)
  - Check cross-task consistency after each approval
  - Allow maximum 2 consistency interventions per task
  - Track and report all revisions and interventions
  - Generate final pipeline summary
- **Temperature**: 0.0 (deterministic)

### Consistency Checks (Controller)

- **T1**: All use cases have actors, requirements uniquely identified
- **T2**: All T1 use cases have specs, operations match flows
- **T3**: All T2 concepts captured, no implementation details
- **T4**: All operations have diagrams, classes match T3
- **T5**: All T4 classes implemented, signatures match
- **T6**: Tests cover T5, use real APIs only

## Research Questions

This agent collection supports investigation of:

1. **Homogeneous vs. Heterogeneous**: Does task-specialized model assignment improve artifact quality over single-model approaches?

2. **Controller Impact**: Does autonomous orchestration with consistency enforcement improve pipeline outcomes compared to manual coordination?

3. **Model-Task Alignment**: Which models perform best on requirements analysis, design, implementation, and testing tasks?

4. **Failure Modes**: Where do heterogeneous pipelines break down? Common failure points?

5. **Determinism**: Are temperature-zero runs reproducible across seeds?

## Troubleshooting

### Agent Not Found

**Symptom**: `@c1-t1-producer` doesn't autocomplete

**Fix**: Reinstall the agent via Command Palette → `Chat: Install Agent from File`

### Model Not Available

**Symptom**: Agent invocation fails with "model not found"

**Fix**: 
```bash
ollama pull <model-name>
# e.g., ollama pull qwen2.5:7b
```

### Ollama Connection Error

**Symptom**: "Failed to connect to 127.0.0.1:11439"

**Fix**: Start Ollama with custom port:
```bash
OLLAMA_HOST=127.0.0.1:11439 ollama serve
```

### OOM Kills (Heterogeneous Configs)

**Symptom**: Process dies mid-pipeline with no error

**Fix**: Configure Ollama to unload models:
```bash
launchctl setenv OLLAMA_MAX_LOADED_MODELS 1
launchctl setenv OLLAMA_KEEP_ALIVE 30s
# Restart Ollama
```

### Controller Stuck

**Symptom**: Controller repeats same request to agent

**Fix**: 
- Check revision count hasn't exceeded 5
- Verify consistency interventions haven't exceeded 2 per task
- If stuck, terminate and inspect last artifact manually

### Wrong Model Invoked

**Symptom**: C2 task uses wrong model (e.g., T4 uses llama3 instead of mistral)

**Fix**: 
- Verify you're invoking the correct config's agent (e.g., `@c2-t4-producer` not `@c1-t4-producer`)
- Check agent frontmatter `model:` field matches expected model

## File Listing

### C1 (12 agents)
- `c1/t1-producer.agent.md`, `c1/t1-reviewer.agent.md`
- `c1/t2-producer.agent.md`, `c1/t2-reviewer.agent.md`
- `c1/t3-producer.agent.md`, `c1/t3-reviewer.agent.md`
- `c1/t4-producer.agent.md`, `c1/t4-reviewer.agent.md`
- `c1/t5-producer.agent.md`, `c1/t5-reviewer.agent.md`
- `c1/t6-producer.agent.md`, `c1/t6-reviewer.agent.md`

### C2 (12 agents)
- `c2/t1-producer.agent.md`, `c2/t1-reviewer.agent.md`
- `c2/t2-producer.agent.md`, `c2/t2-reviewer.agent.md`
- `c2/t3-producer.agent.md`, `c2/t3-reviewer.agent.md`
- `c2/t4-producer.agent.md`, `c2/t4-reviewer.agent.md`
- `c2/t5-producer.agent.md`, `c2/t5-reviewer.agent.md`
- `c2/t6-producer.agent.md`, `c2/t6-reviewer.agent.md`

### C3 (13 agents)
- `c3/t1-producer.agent.md`, `c3/t1-reviewer.agent.md`
- `c3/t2-producer.agent.md`, `c3/t2-reviewer.agent.md`
- `c3/t3-producer.agent.md`, `c3/t3-reviewer.agent.md`
- `c3/t4-producer.agent.md`, `c3/t4-reviewer.agent.md`
- `c3/t5-producer.agent.md`, `c3/t5-reviewer.agent.md`
- `c3/t6-producer.agent.md`, `c3/t6-reviewer.agent.md`
- `c3/controller.agent.md`

### C4 (13 agents)
- `c4/t1-producer.agent.md`, `c4/t1-reviewer.agent.md`
- `c4/t2-producer.agent.md`, `c4/t2-reviewer.agent.md`
- `c4/t3-producer.agent.md`, `c4/t3-reviewer.agent.md`
- `c4/t4-producer.agent.md`, `c4/t4-reviewer.agent.md`
- `c4/t5-producer.agent.md`, `c4/t5-reviewer.agent.md`
- `c4/t6-producer.agent.md`, `c4/t6-reviewer.agent.md`
- `c4/controller.agent.md`

**Total**: 50 agents + 1 README = 51 files

## Related

- **Pipeline Implementation**: `Multi-agent-review-newExperiment/pipeline/`
- **Case Studies**: `Multi-agent-review-newExperiment/pipeline/case_studies/`
- **Baseline Paper**: `interactive_llm_agent_review.pdf`

## License

Research artifact accompanying PhD work in software engineering and secure code generation.
