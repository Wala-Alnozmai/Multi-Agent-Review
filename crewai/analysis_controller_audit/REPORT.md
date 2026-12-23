# Why the controller does not reliably improve this pipeline

Read-only audit of the matched CrewAI batch. All scores use a 0–100 scale; differences use percentage points (pp).

## Findings summary — observations versus hypotheses

Data shows: The reported CrewAI means are correct. Each configuration has three case studies at seed 1, not three repeat runs of the same problem. Every main paired 95% confidence interval includes zero. Homogeneous + controller minus heterogeneous is +0.66 pp consistency and −5.76 pp completeness. These results do not establish superiority or equivalence. The nine audited largest task losses use a name-coverage proxy because the primary metrics exist only for final output. They represent three pipelines, not nine independent runs. Traces confirm repeated unsupported complaints, unreviewed revisions, deletion of emitted content, and Student/Course examples entering unrelated domains. Two within-run T5 rescoring checks show local score reductions after revisions. However, two heterogeneous pairs already differ at T1 before any controller action. Their full differences cannot be assigned to the controller. The nearby Hermes runs have the same heterogeneous means and matching audited controller traffic. They do not show an opposite platform effect. Hypotheses: Misaligned traceability demands cause unnecessary revisions; feedback based on partial artifacts produces unsafe changes; specialized workers may outperform the homogeneous workers. The traces support testing these mechanisms, but do not establish their average causal effects. A uniform model team with a coordinator is not inherently strongest. This controller checks and requests revisions; it does not choose better task decompositions or guarantee correction.

# A. Data check

Source: controlleragent/results_crewai/. The 12 evaluation files reproduce all four configuration means. Offline scoring from the original T4/T5 artifacts matches every stored metric (12/12). Each configuration contains CS1 UCRAS, CS2 SHEMS and CS4 CKMS, all at seed 1. No CrewAI cell has a second evaluated run in this root.

Scope correction: T1 models requirements/use cases; T2 specifies use cases; T3 produces a conceptual domain model; T4 combines sequence diagrams and design classes; T5 emits Java; T6 emits JUnit tests. Tasks use their immediate predecessor. Evidence: pipeline/maspipe/tasks.py:662–667, 815–823 and 952–959.

Metric definitions: completeness is the fraction of ground-truth requirements whose required token groups occur in extracted production Java. Consistency averages ground-truth concept presence, operation presence and T4 design-class name presence in that Java. It omits the design component when no class declaration is extracted. Judge is null. Matching uses substrings or class-name text, not compiled behavior. Comments can therefore contribute evidence. Neither metric proves correctness or test adequacy. Evidence: pipeline/maspipe/evaluate.py:110–121, 162–184, 187–235; configs/c3_heterogeneous_controller.yaml:54.

| Configuration | n | Consistency mean | SD | 95% CI | Completeness mean | SD | 95% CI |
| --- | --- | --- | --- | --- | --- | --- | --- |
| C1 — Homogeneous | 3 | 57.56 | 0.27 | [56.90, 58.22] | 30.27 | 16.58 | [-10.91, 71.44] |
| C2 — Heterogeneous | 3 | 64.18 | 12.46 | [33.22, 95.14] | 42.03 | 11.86 | [12.58, 71.49] |
| C3 — Heterogeneous + controller | 3 | 44.74 | 26.56 | [-21.23, 110.70] | 33.70 | 12.95 | [1.53, 65.87] |
| C4 — Homogeneous + controller | 3 | 64.84 | 9.76 | [40.61, 89.08] | 36.27 | 11.89 | [6.74, 65.80] |

Intervals use mean ± t(0.975, df=2) × sample SD / √3. They describe variation across these cases, not repeat-run generation noise. Case selection is fixed and normality cannot be checked at n=3; interpret intervals cautiously. Negative lower bounds (C1 completeness, C3 consistency) are unbounded t-interval artifacts, not possible negative scores.

## Paired uncertainty

| Comparison | Metric | Mean Δ | SD of Δ | 95% paired CI | Exact sign-flip p | Conclusion |
| --- | --- | --- | --- | --- | --- | --- |
| C3-C2 | consistency | -19.44 | 15.13 | [-57.04, 18.15] | 0.25 | Unresolved |
| C3-C2 | completeness | -8.33 | 18.62 | [-54.59, 37.93] | 0.75 | Unresolved |
| C4-C1 | consistency | 7.28 | 9.66 | [-16.72, 31.28] | 0.5 | Unresolved |
| C4-C1 | completeness | 6.01 | 11.77 | [-23.22, 35.24] | 0.5 | Unresolved |
| C4-C2 | consistency | 0.66 | 19.28 | [-47.23, 48.56] | 1.0 | Unresolved |
| C4-C2 | completeness | -5.76 | 15.70 | [-44.77, 33.25] | 1.0 | Unresolved |

Pairing uses the same case and seed. Every main contrast includes zero: do not rank configurations from these differences. Exact two-sided sign-flip tests agree; with three pairs their smallest attainable p-value is 0.25. This does not prove equal performance. Repeat-seed noise remains unmeasured. Sign-flip inference also assumes suitable symmetry/exchangeability; the study does not randomly assign these three cases.

## Duplicates and copied-table checks

The CrewAI summary CSV matches all 12 original evaluation files. Repeated discrete scores are genuine scorer outputs, not evidence of copied cells. Examples: C1/CS1 and C1/CS2 both have 57.41 consistency; three cells have 29.41 completeness. Full duplicate groups are stored in audit_statistics.json.

Across platforms, 59/72 task artifacts are byte-identical and 10/12 metric pairs are identical. C2–C4 configuration means match exactly; C3/CS1 differs only at T1 among final artifacts. All nine audited task trajectories have identical model requests and responses in the corresponding Hermes controller runs. Shared evidence is not an independent replication. Hermes contains 13 evaluated folders: the full batch uses 12 latest cell runs and excludes an older same-seed C1/CS1 pilot. No older pilot is counted as an independent seed.

# B. Paired task and phase comparison

The evaluator has no primary per-task completeness/consistency series. Do not invent one. For localization only, this audit uses P = ½(concept-name coverage + operation-name coverage) in each full artifact. P is not requirement completeness, semantic consistency, correctness, or test coverage. Ground-truth names are used only for this offline analysis. The underlying coverage is rounded to four decimals, giving at most 0.01 pp rounding uncertainty in a difference.

Below: with-controller minus without-controller for each task, matched case and seed. Each cell is a single observation; no task-specific generation-noise estimate exists. Changes are descriptive, not statistically established controller effects.

| Pair | Case | T1 | T2 | T3 | T4 | T5 | T6 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| C3-C2 | UCRAS | +0.00 | +5.56 | +6.25 | +11.80 | +11.80 | +6.25 |
| C3-C2 | SHEMS | +0.00 | +1.11 | -3.89 | -9.45 | -35.55 | -35.55 |
| C3-C2 | CKMS | +0.00 | +0.00 | -6.25 | -22.91 | -16.66 | -11.11 |
| C4-C1 | UCRAS | +0.00 | +0.00 | +0.00 | -11.80 | -5.55 | -11.80 |
| C4-C1 | SHEMS | +0.00 | +0.00 | +0.00 | +5.55 | +21.67 | -5.00 |
| C4-C1 | CKMS | +0.00 | +0.00 | +0.00 | +0.00 | +16.66 | +11.11 |

Largest heterogeneous losses: SHEMS T5/T6 (−35.55 pp), CKMS T4 (−22.91), CKMS T5 (−16.66). Largest homogeneous losses: UCRAS T4/T6 (−11.80). Largest gains: homogeneous SHEMS T5 (+21.67), homogeneous CKMS T5 (+16.66), heterogeneous UCRAS T4/T5 (+11.80). Gains are also descriptive; some occur without a local revision.

| Task | Phase | Heterogeneous mean ΔP | Homogeneous mean ΔP |
| --- | --- | --- | --- |
| T1 | Requirements | +0.00 | +0.00 |
| T2 | Requirements | +2.22 | +0.00 |
| T3 | Design | -1.30 | +0.00 |
| T4 | Design | -6.85 | -2.08 |
| T5 | Implementation | -13.47 | +10.93 |
| T6 | Testing | -13.47 | -1.90 |

C2/C3 UCRAS and SHEMS produce different T1 responses to identical model, messages and decoding options before controller action. The remaining four pairs share identical T1 traffic. Seed 1 and temperature zero do not make every response identical. This pre-intervention divergence confounds treatment attribution, even where the T1 coverage proxy is unchanged.

# C. Largest task-pair losses: trace evidence

Ranking uses ΔP across all 36 CrewAI task pairs. The nine largest losses with verified traces follow: seven belong to C3, two to C4; they cover only three distinct pipelines. The tenth-largest loss, C4 UCRAS T5 (−5.56 pp), has no local controller revision at T5 and was not trace-audited. Mode labels describe verified mechanisms or exposures, not percentages of the score loss caused by each mechanism. Full source paths, verbatim requests/responses and before/after artifacts appear in trace_audit_verified.json.

## 1. C3 SHEMS T5: ΔP -35.55 pp

Controller revisions remove the previously emitted RealTimeData and Anomaly classes and finish with Resident/Preference plus an explicit placeholder. This is concrete local information loss, not just shrink. T4 names many classes absent from final Java. T3 revision introduced enrollment concepts that T4 and initial T5 inherit, but that does not isolate the cause of the pairwise proxy loss.

The controller received the FIRST valid fallback (producer seq21, 3312 stripped characters), not last rejected producer seq29. Both contain RealTimeData/Anomaly; final revision removes these class definitions. The pre-controller fallback was not reviewer-approved.

Confirmed labels: M2, M3, M7, N2. Possible, not counted: M10.

```text
public class RealTimeData {
    private float generation;
    private float consumption;
    private float batteryStateOfCharge;

```
Source: controlleragent/results_crewai/c3_heterogeneous_controller/cs2_shems/seed1-20261006-164514/model_calls.jsonl, JSONL line 21, producer, T5

```text
(and so on for all other classes...)

Please note that the above code is a basic implementation and does not include all the methods and attributes specified in the design model. You would need to add the missing methods and attributes based on your specific requirements.
```
Source: controlleragent/results_crewai/c3_heterogeneous_controller/cs2_shems/seed1-20261006-164514/model_calls.jsonl, JSONL line 34, producer_controller_revision, T5

## 2. C3 SHEMS T6: ΔP -35.55 pp

No T6 controller revision. Tests retain Resident/Preference getters from T5, but invent missing Course/Registration and RealTimeData temperature/humidity/light methods. This is not faithful propagation alone: downstream invention contributes. Missing energy implementation is an upstream limitation, not a quantified causal explanation.

Confirmed labels: N2. Possible, not counted: M10, M7.

```text
    public void testGetTemperature() {
        assertEquals(0.0, realTimeData.getTemperature());
    }

```
Source: controlleragent/results_crewai/c3_heterogeneous_controller/cs2_shems/seed1-20261006-164514/model_calls.jsonl, JSONL line 35, producer, T6

The selected T5 source defines no RealTimeData class or getTemperature method. T6 has no controller revision. The absent API is a worker invention; do not label it a local controller rewrite.

## 3. C3 CKMS T4: ΔP -22.91 pp

T3 controller revision introduces Course/Student/Registration; T4 producer then explicitly emits enrollment sequences and classes. Concrete cross-phase off-domain propagation is visible. Off-domain content predates the T4 revision, so local N1 is rejected. Key already has expirationStatus and cryptographicPolicy fields: repeated controller absence claims are contradicted by the artifact, including within the first 8000 characters. Revision also corrupts a CryptographicPolicy constructor line and removes its closing class brace.

Confirmed labels: M3, M4, M10, N3. Possible, not counted: M2, M7.

```text
INCONSISTENT: Key.expirationStatus  - The new artifact does not specify an `ExpirationStatus` for the `Key` class. 
```
Source: controlleragent/results_crewai/c3_heterogeneous_controller/cs4_ckms/seed1-20261006-165559/model_calls.jsonl, JSONL line 17, controller, T4

```text
  -cryptographicPolicy: CryptographicPolicy
  -expirationStatus: ExpirationStatus

  +Key(keyId: String, keyType: String, algorithm: String, intendedUse: String, rotationSchedule: String, expirationDate: String, vault: Vault, keyMaterial: KeyMaterial, cryptographicPolicy: CryptographicPolicy): void
```
Source: controlleragent/results_crewai/c3_heterogeneous_controller/cs4_ckms/seed1-20261006-165559/model_calls.jsonl, JSONL line 15, producer, T4

## 4. C3 CKMS T5: ΔP -16.66 pp

Last reviewed Java emits Course/Student/Registration; revision removes them and removes ExpirationStatus.getExpirationStatus. These are definite emitted-content losses, although deleting off-domain classes may be desirable rather than harmful. Key.associate changes to take KeyRequest despite design associate() having no parameter; design assigns vaultId via assign, not develop. Repeated controller demand is therefore not a faithful signature check. A truncated design view is not sufficient to prove harmful omission.

Confirmed labels: M2, M3, M4, M7, N3. Possible, not counted: M10.

```text
INCONSISTENT: Key.associate() - The `associate()` method in the new artifact does not take a `KeyRequest` parameter, while the UML diagram specifies that the `Key` object should be associated with a `KeyRequest`. 
```
Source: controlleragent/results_crewai/c3_heterogeneous_controller/cs4_ckms/seed1-20261006-165559/model_calls.jsonl, JSONL line 31, controller, T5

```text
  +associate(): KeyRequest
```
Source: controlleragent/results_crewai/c3_heterogeneous_controller/cs4_ckms/seed1-20261006-165559/model_calls.jsonl, JSONL line 20, producer_controller_revision, T4

```text
    public Key associate(KeyRequest keyRequest)   {
        return new Key(null, null, null, null, null, null, null, null, null, null, null, null, null);
```
Source: controlleragent/results_crewai/c3_heterogeneous_controller/cs4_ckms/seed1-20261006-165559/model_calls.jsonl, JSONL line 34, producer_controller_revision, T5

## 5. C4 UCRAS T4: ΔP -11.80 pp

T4 is not revised: producer response is the final artifact. Upstream T2 revision drops Generate Utilization Reports and T3 adds a prerequisite self-association; however T4 omissions are not traced specifically to the lost report. No confirmed harmful propagation mechanism for this pairwise score loss.

Confirmed labels: None. Possible, not counted: M10.

```text
CONSISTENT
```
Source: controlleragent/results_crewai/c4_homogeneous_controller/cs1_ucras/seed1-20261006-170453/model_calls.jsonl, JSONL line 17, controller, T4

The selected producer response at line 15 is the unchanged final T4 artifact. A worse pair score does not establish a harmful local override.

## 6. C4 UCRAS T6: ΔP -11.80 pp

Revision wraps the same tests in a Java fence plus introduction; unified diff shows no test-body change. The reported between-configuration loss is not a demonstrated harmful T6 override. Upstream differences exist but do not establish causal propagation.

Confirmed labels: M3. Possible, not counted: M10.

```text
Here is the complete corrected artifact:

```java
// File: ucras/StudentTest.java
```
Source: controlleragent/results_crewai/c4_homogeneous_controller/cs1_ucras/seed1-20261006-170453/model_calls.jsonl, JSONL line 24, producer_controller_revision, T6

Before/after diff adds framing and a Java fence only. The test bodies do not change. The re-review gap exists, but this revision is not evidence of test degradation.

## 7. C3 CKMS T6: ΔP -11.11 pp

Controller semantic replies are CONSISTENT; deterministic unfenced-code finding triggers both revisions. Revision still lacks fences and changes tests: request.generate expectation becomes Key rather than KeyEvent, and several assertions weaken from equality to non-null/unrelated constant checks. No size-shrink inference is valid: revised local response grows. Partial views are an exposure, not established harm.

Confirmed labels: M3, M4. Possible, not counted: M2, M10.

```text
        assertTrue(report.getKey().equals(key));
```
Source: controlleragent/results_crewai/c3_heterogeneous_controller/cs4_ckms/seed1-20261006-165559/model_calls.jsonl, JSONL line 35, producer, T6

```text
        assertTrue(report.getKey() != null);
```
Source: controlleragent/results_crewai/c3_heterogeneous_controller/cs4_ckms/seed1-20261006-165559/model_calls.jsonl, JSONL line 40, producer_controller_revision, T6

A formatting complaint changes test semantics. No post-revision worker reviewer checks the weakened assertion. The revision still lacks the requested fences.

## 8. C3 SHEMS T4: ΔP -9.45 pp

Upstream T3 revision creates Student/Course/Enrollment. T4 already references Registration, but second T4 revision adds explicit Enroll Student in Course sequence and Enrollment/Registration classes. All three RealTimeData fields alleged absent are present in original and both revisions. Repeated unsupported findings trigger unreviewed revisions.

Confirmed labels: M3, M4, M10, N1, N2, N3. Possible, not counted: M7.

```text
INCONSISTENT:  RealTimeData.generation,  The new artifact does not specify a generation attribute for RealTimeData. 
```
Source: controlleragent/results_crewai/c3_heterogeneous_controller/cs2_shems/seed1-20261006-164514/model_calls.jsonl, JSONL line 17, controller, T4

```text
  - generation: float
  - consumption: float
  - batteryStateOfCharge: float
```
Source: controlleragent/results_crewai/c3_heterogeneous_controller/cs2_shems/seed1-20261006-164514/model_calls.jsonl, JSONL line 15, producer, T4

```text
#### 1.3 Enroll Student in Course
```
Source: controlleragent/results_crewai/c3_heterogeneous_controller/cs2_shems/seed1-20261006-164514/model_calls.jsonl, JSONL line 20, producer_controller_revision, T4

## 9. C3 CKMS T3: ΔP -6.25 pp

UC ID preservation demand triggers first revision after semantic CONSISTENT; it introduces Course/Student/Registration. Final revision retains those and removes VaultAccessToken from explicit class declarations. Second controller lists Key--Course, Developer--Vault, SecurityAdministrator--KeyMaterial relationships absent from both upstream use cases and its current domain artifact: verified unsupported relationship findings, not regex-only inference.

Confirmed labels: M2, M3, M4, N1, N3. Possible, not counted: M10.

```text
INCONSISTENT: Key -- Course : develops (1, 0..*) 
```
Source: controlleragent/results_crewai/c3_heterogeneous_controller/cs4_ckms/seed1-20261006-165559/model_calls.jsonl, JSONL line 13, controller, T3

```text
- Course: courseId, courseName, credits
- Student: studentId, name, email, studentNumber
- Registration: registrationId, student, course, registrationDate
```
Source: controlleragent/results_crewai/c3_heterogeneous_controller/cs4_ckms/seed1-20261006-165559/model_calls.jsonl, JSONL line 14, producer_controller_revision, T3

The first semantic reply is CONSISTENT, but missing UC identifiers triggers revision. The task prompt itself includes Student/Course examples. This supports a template-contamination mechanism, not proof that the examples alone caused the change.

# D. Failure-mode counts and attribution limits

Count unit: one audited configuration/case/task. Several modes can apply to one entry. Counts refer to the nine audited entries, not all controller interventions. A zero means not observed in this sample. M6 is not measurable from these traces; parameter count is not an ability test. C1/C2 have no controller and are comparison sources, not zero-failure conditions.

| Verified mechanism/exposure | CrewAI C3 /7 | CrewAI C4 /2 | Hermes matched C3 /7 | Hermes matched C4 /2 |
| --- | --- | --- | --- | --- |
| M1 — Bad task decomposition/delegation | 0 | 0 | 0 | 0 |
| M2 — Emitted content deleted during revision | 3 | 0 | 3 | 0 |
| M3 — Changed worker artifact without post-revision worker review | 6 | 1 | 6 | 1 |
| M4 — Misaligned ID demand or repeated unresolved instructions | 5 | 0 | 5 | 0 |
| M5 — Role confusion | 0 | 0 | 0 | 0 |
| M6 — Controller weaker than workers (not established) | Not established | Not established | Not established | Not established |
| M7 — Design-to-code class/signature mismatch | 2 | 0 | 2 | 0 |
| M8 — Controller-induced overflow/timeout/token cutoff | 0 | 0 | 0 | 0 |
| M9 — Controller ends pipeline early | 0 | 0 | 0 | 0 |
| M10 — Concrete off-domain content inherited by next phase | 2 | 0 | 2 | 0 |
| N1 — Off-domain example content added by local revision | 2 | 0 | 2 | 0 |
| N2 — Different T1 response before controller action | 3 | 0 | 3 | 0 |
| N3 — Controller contradiction claim unsupported by shown artifact | 4 | 0 | 4 | 0 |

Hermes columns examine the SAME matched tasks, not its independently selected worst cases. Requests and responses match in all three relevant controller trajectories. Do not add these columns together or treat them as independent replication. M2 counts emitted-content deletion, not proven harmful truncation. CKMS deletion includes off-domain classes whose removal may be desirable. M3 does not prove the earlier artifact was correct; SHEMS/CKMS T5 enter the controller as rejected fallbacks. M10 counts only explicit off-domain inheritance, not every task with a changed predecessor.

## Local rescoring checks

| Same C3 run, fixed final T4 | Consistency before → after T5 revision | Completeness before → after | Extracted production files |
| --- | --- | --- | --- |
| SHEMS | 17.78 → 14.44 | 25.00 → 18.75 | 4 → 2 |
| CKMS | 62.04 → 55.79 | 41.18 → 41.18 | 16 → 13 |

These offline substitutions isolate the stored T5 revision’s score change while holding T4 fixed. They are not new generation experiments or estimates of the full pipeline effect. SHEMS loses RealTimeData/Anomaly definitions; CKMS loses design-name matches. The whole C2–C3 difference also contains upstream changes, changed design denominators and pre-intervention response variation. No defensible percentage of the mean drop can be assigned to any one mode.

The strongest explanation supported within these stored trajectories is revision-induced damage and prompt/domain drift, not bad task delegation. The mean heterogeneous drop remains a descriptive result with unresolved uncertainty. Uniform teams also need independent correctness checks: all C4 design-trace scores are 1.0, while only one C4 production build compiles. Name agreement does not guarantee working Java.

# E. What the platforms actually implement

| Component | CrewAI run implementation | Nearby Hermes implementation |
| --- | --- | --- |
| Process | Python sequential T1–T6; single-agent/single-task Crew calls | Same application-level task chain; real AIAgent loop with one iteration |
| Controller authority | Detect contradictions; ask task producer to revise; no dynamic decomposition | Same control policy |
| Delegation | Python run_single_task; not a native hierarchical manager | Same explicit dispatch; no delegation tool |
| Memory/context | Python artifacts ledger; prompts include immediate predecessor | Same ledger; tools, memory, persistence and compression disabled |
| Semantic view | Predecessor clipped to 6000 characters; candidate to 8000 | Same clipping |
| Revision safety | Candidate clipped to 8000; structural validation only; no worker re-review | Same gap; last revision not followed by another consistency check |
| Handoff | C3/C4 also add deterministic orchestrator; fail_fast=false advances nonempty failures | Same bundle |
| Prompt transport | Native adapter sends aligned role/goal/backstory plus task/expected output | Matching native model messages/options |

Evidence: maspipe/pipeline.py:153–163, 378–410, 423–449; controller.py:216–227, 269–311; orchestrator.py:151–200, 216–229, 242–300; native_llm.py:36–41, 67–91; hermespipe/runtime.py:125–156. Paths are relative to each platform’s pipeline directory. Verified source excerpts are retained in architecture_audit_verified.json. Current source establishes implementation; stored calls establish actual historical traffic. Do not infer historical reviewer-parser behavior solely from current code.

Model assignments: C1/C4 workers use llama3:8b; C4 controller also uses llama3:8b. C2/C3 use granite3.3:8b (T1/T2), mistral:7b (T3/T4), deepseek-coder:6.7b (T5), and qwen2.5-coder:7b-instruct-q4_K_M (T6). C3 controller uses gemma2:9b-instruct-q6_K. Each producer/reviewer pair shares its task model. Manifests and recorded model names confirm these assignments; C4’s opening Gemma comment is stale.

The nearby Hermes C2/C3 means and their drop equal CrewAI exactly. No implementation difference in these data explains an opposite heterogeneous effect because that effect is absent. CrewAI/Hermes are aligned implementations, not two independent treatments of hierarchy or shared memory. A comparison with another platform needs that platform’s actual logs.

Additional implementation risks, not assigned causal counts: the controller treats blank/unrecognized semantic replies as no findings. A lowercase inconsistent: parser probe raises IndexError because selection and splitting use different case handling. These offline probes show defects, not evidence that they caused the audited losses. Controller settings also add both semantic checks and deterministic handoffs, so C3–C2/C4–C1 are bundled treatments. Average model-call counts rise from 20 to 38.33 for heterogeneous and 12 to 24.33 for homogeneous.

# F. Top three hypotheses and controlled tests

## 1. Contract mismatch drives unnecessary revision and domain contamination

Evidence: T3 semantic CONSISTENT still triggers UC-label complaints; the revised CKMS domain model introduces Course/Student. Shared prompts contain those examples. Test a versioned 2×2 ablation: current versus aligned ID contract, crossed with case-specific versus neutral examples. Hold models, predecessor artifacts, seed, decoding and revision cap fixed. Do not change both factors in one undiagnosable comparison. Prediction: fewer unnecessary revisions and fewer foreign classes, without lower final completeness. Reject this explanation if these outcomes do not improve with adequate paired replication.

## 2. Revision authority is unsafe without full evidence and re-review

Evidence: fixed 6000/8000-character clips, no worker re-review, false absence complaints about visible fields, and two T5 local score reductions. Use a versioned factorial test: clipped versus full artifacts crossed with current revisions versus re-reviewed revisions. Keep the controller model and workers fixed. Include a review-only baseline that cannot change artifacts. Use an explicit token policy; do not silently clip when full input exceeds the window. Prediction: re-review prevents harmful local edits; full artifacts help only where omissions matter. Measure candidate-to-final score changes, compilation and fixed acceptance outcomes. Reject truncation as the cause if full context alone does not help.

## 3. Phase specialization and controller-model interactions—not uniformity—govern the outcome

Evidence: C4 versus C2 changes worker families, while C3 versus C4 changes both workers and controller model. Traces cannot show that Gemma is intrinsically weaker. Branch identical pre-controller artifacts into no controller, Gemma controller and Llama controller, for both worker sets. Hold controller prompts, decoding and revision budgets fixed; block by case/seed and randomize execution order. Replay shared pre-controller candidates to remove the observed T1 divergence. Prediction: an interaction between worker set and controller model, or disappearance of the aggregate difference after pairing is fixed. Reject a controller-ability claim if the model contrast is not resolved by paired intervals and fixed acceptance results.

For all tests: create a new protocol/version; preserve these runs. Predefine a smallest meaningful improvement and a sample-size plan from pilot variance. Use repeated seeds per case, analyze paired changes within case, and do not count T1–T6 or platform duplicates as independent runs. Report uncertainty separately for stochastic repeats and case generalization. Blindly score final Java/tests with fixed acceptance checks as well as the original name-based metrics. Report cost and failure rate. Do not tune evaluation thresholds after inspecting treatment results.

# Reproducibility and delivered evidence

Original result files were read-only. No models were called and no new pipeline runs were started. Metric recomputation verifies 12/12 CrewAI scores; source verification checks 169 verbatim trace excerpts, 33 executable-source excerpts and 240 unchanged result-file hashes. The report corrects a first-valid fallback misidentification in SHEMS T5 and removes heuristic propagation/hallucination labels that the original counting script could not substantiate.

Audit directory: /Users/obiedaananbeh/Documents/PhD Work/OpenClow-Multi-Agent-Review/controlleragent/analysis_controller_audit. Files: recompute.py; statistics_audit.py; verify_evidence.py; audit_statistics.json; primary_scores.csv; task_pairs.csv; metric_validation.json; source_hashes.json; counterfactual_t5.json; trace_audit_verified.json; architecture_audit_verified.json. Reproduce with the isolated CrewAI interpreter for recompute.py, then system Python with scipy for statistics_audit.py. The full report is Controller_Findings.docx and REPORT.md.
