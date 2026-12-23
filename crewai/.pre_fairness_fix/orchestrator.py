"""HADES-style orchestrator for multi-agent SDLC pipeline.

The orchestrator coordinates full software development lifecycle tasks by delegating
to specialist Producer-Reviewer pairs and enforcing handoff contracts before allowing
the next task to begin.

Key Design Principles:
1. Orchestrator DELEGATES work but NEVER generates artifacts itself
2. Handoff contracts are validated BEFORE the next task starts
3. Can fail-fast if critical contracts are violated
4. Produces comprehensive integration reports
5. All interventions are logged for transparency

Architecture:
    User → Orchestrator.orchestrate(system_description, pipeline)
              ↓
           Delegates T1 to Pipeline.run_single_task()
              ↓
           T1 returns artifact
              ↓
           Validates T1 handoff contract
              ↓ (if pass)
           Delegates T2
              ...
              ↓
           Integration report
"""

from __future__ import annotations

import dataclasses
import json
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

from .config import CaseStudy, ModelSpec
from .handoff_contracts import HANDOFF_CONTRACTS, validate_handoff
from .ollama_models import ensure_context_model


@dataclasses.dataclass
class HandoffValidation:
    """Result of validating one artifact against its handoff contract."""
    
    task_id: str
    status: str  # "passed", "failed", "passed_after_revision"
    violations: List[str]
    revisions_attempted: int
    revisions_successful: int
    seconds: float
    
    def to_dict(self) -> Dict[str, Any]:
        return dataclasses.asdict(self)


class Orchestrator:
    """HADES-style orchestrator that delegates work and validates handoffs.
    
    The orchestrator receives the system description, delegates each SDLC phase
    to Producer-Reviewer pairs in strict sequential order, validates handoff
    contracts between phases, and produces a final integration report.
    
    Unlike the post-production controller, the orchestrator:
    - Drives execution (not driven by pipeline)
    - Validates BEFORE next phase (not after completion)
    - Can fail-fast on critical violations
    - Never generates content itself
    """
    
    def __init__(
        self,
        spec: ModelSpec,
        case_study: CaseStudy,
        task_order: List[str],
        tasks_map: Dict[str, Any],
        seed: int,
        policy: Dict[str, Any] | None = None,
        log=print
    ):
        """Initialize the orchestrator.
        
        Args:
            spec: Model specification for the orchestrator
            case_study: Case study being processed
            task_order: Ordered list of task IDs (e.g., ["T1", "T2", ...])
            tasks_map: Map of task IDs to task specifications
            seed: Random seed for deterministic execution
            policy: Orchestrator policy settings
            log: Logging function
        """
        # Model setup
        if spec.provider == "ollama" and spec.num_ctx:
            tag, _ = ensure_context_model(spec.model, spec.num_ctx)
            spec = dataclasses.replace(spec, model=tag)
        
        self.spec = spec.with_seed(seed)
        self.case = case_study
        self.task_order = task_order
        self.tasks_map = tasks_map
        self.seed = seed
        self.log = log
        
        # Policy settings
        policy = policy or {}
        self.max_revision_rounds = int(policy.get("max_revision_rounds", 2))
        self.enforce_contracts = policy.get("enforce_handoff_contracts", True)
        self.fail_fast = policy.get("fail_fast", True)
        
        # State
        self.artifacts: Dict[str, str] = {}
        self.validations: List[HandoffValidation] = []
        self.current_phase: str = ""
        
        # Log orchestrator initialization
        self.log(f"\n🎯 Orchestrator initialized: {self.spec.litellm_model}")
        self.log(f"   Policy: max_revisions={self.max_revision_rounds}, "
                 f"enforce_contracts={self.enforce_contracts}, "
                 f"fail_fast={self.fail_fast}")
    
    # ========================================================================
    # Main Orchestration Loop
    # ========================================================================
    
    def orchestrate(
        self, 
        system_description: str, 
        pipeline: Any
    ) -> Dict[str, Any]:
        """Main orchestration loop: delegate each task and validate handoffs.
        
        Args:
            system_description: The system requirements/description
            pipeline: Pipeline instance with run_single_task() method
            
        Returns:
            Integration report with all artifacts and validation results
        """
        self.log("=" * 80)
        self.log("🎯 ORCHESTRATOR MODE: Coordinating SDLC phases")
        self.log("=" * 80)
        self.log(f"   Case Study: {self.case.name}")
        self.log(f"   Task Sequence: {' → '.join(self.task_order)}")
        self.log(f"   Orchestrator Model: {self.spec.model}")
        self.log(f"   Handoff Enforcement: {'ON' if self.enforce_contracts else 'OFF'}")
        self.log(f"   Fail-Fast: {'ON' if self.fail_fast else 'OFF'}")
        self.log("=" * 80)
        
        start_time = time.time()
        completed_tasks = []
        failed_task = None
        
        for task_id in self.task_order:
            self.current_phase = task_id
            task_spec = self.tasks_map[task_id]
            
            self.log(f"\n{'=' * 80}")
            self.log(f"📍 Phase: {task_id} — {task_spec.name}")
            self.log(f"{'=' * 80}")
            
            # Delegate to Producer-Reviewer pair
            artifact = self._delegate_phase(task_id, pipeline)
            
            if not artifact:
                self.log(f"❌ {task_id} failed to produce artifact")
                failed_task = task_id
                break
            
            # Validate handoff contract
            validation = self._validate_handoff(task_id, artifact)
            self.validations.append(validation)
            
            # Check if validation passed
            if validation.status == "failed":
                self.log(f"⚠️  {task_id} failed handoff validation:")
                for v in validation.violations[:5]:
                    self.log(f"     · {v}")
                
                if self.enforce_contracts and self.fail_fast:
                    self.log(f"❌ Stopping orchestration (fail-fast mode)")
                    failed_task = task_id
                    break
                else:
                    self.log(f"⚠️  Accepting with warnings (enforce_contracts=False)")
            
            # Accept artifact
            self.artifacts[task_id] = artifact
            completed_tasks.append(task_id)
            
            status_icon = "✅" if validation.status == "passed" else "⚠️"
            self.log(f"{status_icon} {task_id} accepted ({validation.status})")
        
        # Generate integration report
        elapsed = time.time() - start_time
        report = self._generate_integration_report(
            system_description, 
            elapsed, 
            completed_tasks,
            failed_task
        )
        
        return report
    
    # ========================================================================
    # Delegation
    # ========================================================================
    
    def _delegate_phase(self, task_id: str, pipeline: Any) -> Optional[str]:
        """Delegate a task to its Producer-Reviewer pair.
        
        Args:
            task_id: Task to delegate (e.g., "T1")
            pipeline: Pipeline instance
            
        Returns:
            Produced artifact, or None if delegation failed
        """
        task_spec = self.tasks_map[task_id]
        self.log(f"   → Delegating to Producer-Reviewer pair...")
        self.log(f"      Task: {task_spec.name}")
        self.log(f"      Upstream: {task_spec.upstream}")
        
        try:
            # Call pipeline's single-task execution
            result = pipeline.run_single_task(task_id, self.artifacts)
            
            if result and result.artifact:
                self.log(f"   ✓ Received artifact ({len(result.artifact)} chars)")
                self.log(f"      Iterations: {result.iterations_used}")
                self.log(f"      Approved: {result.approved}")
                return result.artifact
            else:
                self.log(f"   ✗ No artifact produced")
                return None
                
        except Exception as exc:
            self.log(f"   ✗ Delegation failed: {exc}")
            return None
    
    # ========================================================================
    # Handoff Contract Validation
    # ========================================================================
    
    def _validate_handoff(self, task_id: str, artifact: str) -> HandoffValidation:
        """Validate artifact against its handoff contract.
        
        Args:
            task_id: Task that produced the artifact
            artifact: The artifact to validate
            
        Returns:
            HandoffValidation result
        """
        t0 = time.time()
        
        contract = HANDOFF_CONTRACTS.get(task_id)
        if not contract:
            # No contract defined, accept by default
            self.log(f"   ℹ️  No handoff contract defined for {task_id}")
            return HandoffValidation(
                task_id=task_id,
                status="passed",
                violations=[],
                revisions_attempted=0,
                revisions_successful=0,
                seconds=time.time() - t0
            )
        
        self.log(f"   🔍 Validating handoff contract...")
        self.log(f"      Upstream deps: {contract.upstream_dependencies}")
        
        # Run validation function
        violations = validate_handoff(task_id, artifact, self.artifacts)
        
        if not violations:
            self.log(f"   ✓ Handoff contract satisfied")
            return HandoffValidation(
                task_id=task_id,
                status="passed",
                violations=[],
                revisions_attempted=0,
                revisions_successful=0,
                seconds=time.time() - t0
            )
        
        # Violations found
        self.log(f"   ⚠️  Handoff contract violations ({len(violations)}):")
        for v in violations[:5]:
            self.log(f"      · {v}")
        if len(violations) > 5:
            self.log(f"      ... and {len(violations) - 5} more")
        
        # TODO: Implement revision loop if needed
        # For now, report violations but accept
        
        return HandoffValidation(
            task_id=task_id,
            status="failed",
            violations=violations,
            revisions_attempted=0,
            revisions_successful=0,
            seconds=time.time() - t0
        )
    
    # ========================================================================
    # Integration Report
    # ========================================================================
    
    def _generate_integration_report(
        self,
        system_description: str,
        total_seconds: float,
        completed_tasks: List[str],
        failed_task: Optional[str]
    ) -> Dict[str, Any]:
        """Generate final integration report.
        
        Args:
            system_description: Original system description
            total_seconds: Total orchestration time
            completed_tasks: List of successfully completed task IDs
            failed_task: Task that caused orchestration to stop, if any
            
        Returns:
            Integration report dictionary
        """
        successful_phases = [
            v.task_id for v in self.validations 
            if v.status in ("passed", "passed_after_revision")
        ]
        
        failed_phases = [
            v.task_id for v in self.validations
            if v.status == "failed"
        ]
        
        report = {
            "experiment_type": "orchestrator_controlled",
            "orchestrator_model": self.spec.litellm_model,
            "system_description_hash": hash(system_description),
            "policy": {
                "max_revision_rounds": self.max_revision_rounds,
                "enforce_handoff_contracts": self.enforce_contracts,
                "fail_fast": self.fail_fast
            },
            "execution": {
                "total_phases": len(self.task_order),
                "completed_phases": len(completed_tasks),
                "successful_validations": len(successful_phases),
                "failed_validations": len(failed_phases),
                "stopped_at": failed_task,
                "total_seconds": total_seconds
            },
            "phases_completed": completed_tasks,
            "phases_failed": [failed_task] if failed_task else [],
            "handoff_validations": [v.to_dict() for v in self.validations],
            "summary": {
                "total_violations_detected": sum(len(v.violations) for v in self.validations),
                "total_revisions_requested": sum(v.revisions_attempted for v in self.validations),
                "avg_validation_time": (
                    sum(v.seconds for v in self.validations) / len(self.validations)
                    if self.validations else 0.0
                )
            },
            "artifacts_produced": {
                task_id: {
                    "length_chars": len(artifact),
                    "preview": artifact[:200] + "..." if len(artifact) > 200 else artifact
                }
                for task_id, artifact in self.artifacts.items()
            }
        }
        
        # Log summary
        self.log(f"\n{'=' * 80}")
        self.log(f"📊 ORCHESTRATION COMPLETE")
        self.log(f"{'=' * 80}")
        self.log(f"   Completed phases: {len(completed_tasks)}/{len(self.task_order)}")
        if failed_task:
            self.log(f"   ❌ Stopped at: {failed_task}")
        else:
            self.log(f"   ✅ All phases completed")
        self.log(f"   Successful validations: {len(successful_phases)}")
        self.log(f"   Failed validations: {len(failed_phases)}")
        self.log(f"   Total violations: {report['summary']['total_violations_detected']}")
        self.log(f"   Total time: {total_seconds:.1f}s")
        self.log(f"{'=' * 80}")
        
        return report
    
    # ========================================================================
    # Persistence
    # ========================================================================
    
    def write_report(self, path: Path) -> None:
        """Write integration report to JSON file.
        
        Args:
            path: Output path for the report
        """
        report = {
            "orchestrator_model": self.spec.litellm_model,
            "policy": {
                "max_revision_rounds": self.max_revision_rounds,
                "enforce_contracts": self.enforce_contracts,
                "fail_fast": self.fail_fast
            },
            "validations": [v.to_dict() for v in self.validations],
            "summary": {
                "total_phases": len(self.task_order),
                "successful": len([v for v in self.validations if v.status != "failed"]),
                "failed": len([v for v in self.validations if v.status == "failed"]),
                "total_violations": sum(len(v.violations) for v in self.validations),
                "total_revisions": sum(v.revisions_attempted for v in self.validations)
            }
        }
        
        path.write_text(json.dumps(report, indent=2))
        self.log(f"   📝 Integration report written to {path}")
