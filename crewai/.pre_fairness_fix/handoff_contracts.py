"""Handoff contract validation for orchestrator-controlled SDLC tasks.

Each task's output must satisfy a handoff contract before the orchestrator
allows the next task to begin. Contracts define required sections, ID patterns,
forbidden content, and upstream traceability rules.

Design: Deterministic validation first (regex, structure), then semantic validation
(LLM-based) if needed. This follows the original controller's philosophy of
preferring computable checks over model-based checks.
"""

from __future__ import annotations

import re
from typing import Callable, Dict, List


class HandoffContract:
    """Defines what an artifact must contain to pass to the next phase."""
    
    def __init__(
        self,
        task_id: str,
        producing_agent: str,
        receiving_agent: str | None,
        required_sections: List[str],
        required_id_patterns: Dict[str, str],  # {id_type: regex}
        forbidden_content: List[str],
        upstream_dependencies: List[str],
        validation_fn: Callable[[str, Dict[str, str]], List[str]]  # Returns violations
    ):
        self.task_id = task_id
        self.producing_agent = producing_agent
        self.receiving_agent = receiving_agent
        self.required_sections = required_sections
        self.required_id_patterns = required_id_patterns
        self.forbidden_content = forbidden_content
        self.upstream_dependencies = upstream_dependencies
        self.validation_fn = validation_fn


# ============================================================================
# Validation Functions (T1-T6)
# ============================================================================

def validate_t1(artifact: str, artifacts: Dict[str, str]) -> List[str]:
    """T1: Use Case Modeling — Extract requirements, actors, use cases, UML diagram.
    
    Required outputs:
    - Functional requirements with FR identifiers
    - Non-functional requirements with NFR identifiers
    - Actors list
    - Use cases with UC identifiers
    - Use case diagram (PlantUML or description)
    """
    violations = []
    
    # Check for FR identifiers
    fr_matches = re.findall(r'\b(FR\d+)\b', artifact)
    if not fr_matches:
        violations.append("No functional requirement identifiers found (expected FR1, FR2, ...)")
    
    # Check for NFR identifiers
    nfr_matches = re.findall(r'\b(NFR\d+)\b', artifact)
    if not nfr_matches:
        violations.append("No non-functional requirement identifiers found (expected NFR1, NFR2, ...)")
    
    # Check for UC identifiers
    uc_matches = re.findall(r'\b(UC\d+)\b', artifact)
    if not uc_matches:
        violations.append("No use case identifiers found (expected UC1, UC2, ...)")
    
    # Check for required sections (case-insensitive)
    lower_artifact = artifact.lower()
    
    if "actor" not in lower_artifact:
        violations.append("Missing Actors section")
    
    if "use case" not in lower_artifact:
        violations.append("Missing Use Cases section")
    
    if "requirement" not in lower_artifact:
        violations.append("Missing Requirements section")
    
    # Check for forbidden placeholders
    for forbidden in ["TODO", "TBD", "[FILL THIS IN]", "PLACEHOLDER"]:
        if forbidden in artifact:
            violations.append(f"Contains placeholder text: '{forbidden}'")
            break  # Report once
    
    return violations


def validate_t2(artifact: str, artifacts: Dict[str, str]) -> List[str]:
    """T2: Use Case Specification — Detailed specs for every use case.
    
    Required outputs:
    - Specification for each UC from T1
    - System operations with parameters and return types
    
    Upstream traceability:
    - All UC IDs from T1 must appear in T2
    """
    violations = []
    
    # Get T1 UC identifiers
    t1 = artifacts.get("T1", "")
    t1_ucs = set(re.findall(r'\b(UC\d+)\b', t1))
    
    if t1_ucs:
        # Check each T1 UC is mentioned in T2
        t2_ucs = set(re.findall(r'\b(UC\d+)\b', artifact))
        missing_ucs = t1_ucs - t2_ucs
        
        if missing_ucs:
            violations.append(
                f"Missing specifications for {len(missing_ucs)} use case(s) from T1: "
                f"{', '.join(sorted(missing_ucs)[:5])}"
                + (" ..." if len(missing_ucs) > 5 else "")
            )
    
    # Check for system operations section
    lower_artifact = artifact.lower()
    if "system operation" not in lower_artifact and "operation" not in lower_artifact:
        violations.append("Missing System Operations section")
    
    # Check for specification structure (precondition, postcondition, flow)
    has_structure = any(keyword in lower_artifact for keyword in 
                       ["precondition", "postcondition", "main flow", "alternative flow"])
    if not has_structure:
        violations.append("Missing use case specification structure (preconditions, postconditions, flows)")
    
    # Check for forbidden placeholders
    for forbidden in ["TODO", "TBD", "[FILL THIS IN]"]:
        if forbidden in artifact:
            violations.append(f"Contains placeholder text: '{forbidden}'")
            break
    
    return violations


def validate_t3(artifact: str, artifacts: Dict[str, str]) -> List[str]:
    """T3: Domain Modeling — Conceptual class diagram.
    
    Required outputs:
    - Domain classes identified
    - Attributes defined
    - Associations with multiplicities
    - No implementation details (no visibility, no method signatures)
    
    Upstream traceability:
    - Should reference UC IDs from T1/T2
    """
    violations = []
    
    # Check for class/entity mentions
    lower_artifact = artifact.lower()
    has_classes = any(keyword in lower_artifact for keyword in 
                     ["class", "entity", "domain model", "conceptual"])
    
    if not has_classes:
        violations.append("No domain classes or entities identified")
    
    # Check for associations/relationships
    has_relationships = any(keyword in lower_artifact for keyword in
                          ["association", "relationship", "multiplicity", "cardinality"])
    
    if not has_relationships:
        violations.append("Missing associations or multiplicities between domain classes")
    
    # Check for attributes
    has_attributes = any(keyword in lower_artifact for keyword in
                        ["attribute", "property", "field"])
    
    if not has_attributes:
        violations.append("Missing class attributes")
    
    # Check that it's NOT implementation-level (should be conceptual)
    implementation_keywords = ["public", "private", "protected", "void", "return", "implements"]
    has_implementation = any(keyword in artifact for keyword in implementation_keywords)
    
    if has_implementation:
        violations.append("Contains implementation-level details (should be conceptual only)")
    
    # Check for UC traceability (optional but recommended)
    t1_ucs = set(re.findall(r'\b(UC\d+)\b', artifacts.get("T1", "")))
    t3_ucs = set(re.findall(r'\b(UC\d+)\b', artifact))
    
    if t1_ucs and not t3_ucs:
        violations.append("No use case traceability (UC IDs from T1/T2 not referenced)")
    
    return violations


def validate_t4(artifact: str, artifacts: Dict[str, str]) -> List[str]:
    """T4: Design Modeling — Sequence diagrams and design classes.
    
    Required outputs:
    - Sequence diagrams for system operations
    - Design-level classes with visibility, typed attributes, operations
    - Method signatures defined
    - Navigability indicated
    
    Upstream traceability:
    - Should reference system operations from T2
    - Should reference domain classes from T3
    """
    violations = []
    
    lower_artifact = artifact.lower()
    
    # Check for sequence diagrams or interaction descriptions
    has_sequences = any(keyword in lower_artifact for keyword in
                       ["sequence", "interaction", "message", "lifeline", "call"])
    
    if not has_sequences:
        violations.append("Missing sequence diagrams or interaction descriptions")
    
    # Check for design-level details (visibility, types)
    has_design_details = any(keyword in lower_artifact for keyword in
                            ["public", "private", "protected", "visibility"])
    
    if not has_design_details:
        violations.append("Missing design-level visibility specifications")
    
    # Check for typed attributes/operations
    has_types = ":" in artifact  # Common in UML notation (attribute: Type)
    
    if not has_types:
        violations.append("Missing type specifications for attributes or operations")
    
    # Check for method/operation signatures
    has_operations = any(keyword in lower_artifact for keyword in
                        ["operation", "method", "signature", "parameter"])
    
    if not has_operations:
        violations.append("Missing method or operation signatures")
    
    # Check for system operations from T2
    t2 = artifacts.get("T2", "")
    # Look for operation names (simplified check)
    if t2 and "operation" in t2.lower() and "operation" not in lower_artifact:
        violations.append("System operations from T2 not reflected in design")
    
    return violations


def validate_t5(artifact: str, artifacts: Dict[str, str]) -> List[str]:
    """T5: Java Implementation — Complete compilable code.
    
    Required outputs:
    - Java classes in fenced code blocks
    - File headers (// File: ClassName.java)
    - Import statements
    - No TODOs or placeholder implementations
    - Package declarations
    
    Upstream traceability:
    - Should implement design classes from T4
    """
    violations = []
    
    # Check for fenced code blocks
    if "```java" not in artifact and "```" not in artifact:
        violations.append("No fenced Java code blocks found")
    
    # Check for file headers
    if "// File:" not in artifact and "//File:" not in artifact:
        violations.append("Missing file headers (// File: ClassName.java)")
    
    # Check for import statements
    if "import " not in artifact:
        violations.append("No import statements found (classes will not compile)")
    
    # Check for package declarations
    if "package " not in artifact:
        violations.append("Missing package declarations")
    
    # Check for placeholder implementations
    placeholder_patterns = [
        r"//\s*TODO",
        r"//\s*FIXME",
        r"//\s*Implementation",
        r"throw new UnsupportedOperationException",
        r"return null;?\s*//\s*TODO"
    ]
    
    for pattern in placeholder_patterns:
        if re.search(pattern, artifact, re.IGNORECASE):
            violations.append(f"Contains placeholder implementation: {pattern}")
            break
    
    # Check for class definitions
    if not re.search(r'\bclass\s+\w+', artifact):
        violations.append("No class definitions found")
    
    # Check that code is inside fenced blocks (not just prose)
    code_blocks = re.findall(r'```java(.*?)```', artifact, re.DOTALL)
    if code_blocks:
        total_code_chars = sum(len(block) for block in code_blocks)
        if total_code_chars < 200:
            violations.append("Very little code in fenced blocks (likely incomplete)")
    
    return violations


def validate_t6(artifact: str, artifacts: Dict[str, str]) -> List[str]:
    """T6: JUnit Testing — Complete test suite.
    
    Required outputs:
    - JUnit 5 test classes
    - @Test annotations
    - Test methods with assertions
    - Tests for all public methods from T5
    
    Upstream traceability:
    - Should test classes from T5
    """
    violations = []
    
    # Check for JUnit imports
    has_junit = any(pattern in artifact for pattern in 
                   ["import org.junit", "@Test", "import static org.junit"])
    
    if not has_junit:
        violations.append("No JUnit 5 imports or annotations found")
    
    # Check for @Test annotations
    test_count = len(re.findall(r'@Test\b', artifact))
    if test_count == 0:
        violations.append("No @Test annotations found")
    elif test_count < 3:
        violations.append(f"Only {test_count} test method(s) found (likely incomplete)")
    
    # Check for assertions
    assertion_patterns = [
        r'assert\w+\(',
        r'assertEquals',
        r'assertTrue',
        r'assertFalse',
        r'assertNotNull',
        r'Assertions\.'
    ]
    
    has_assertions = any(re.search(pattern, artifact) for pattern in assertion_patterns)
    if not has_assertions:
        violations.append("No JUnit assertions found in tests")
    
    # Check for test class structure
    if not re.search(r'\bclass\s+\w+Test', artifact):
        violations.append("No test classes found (convention: ClassNameTest)")
    
    # Check for fenced code blocks
    if "```java" not in artifact and "```" not in artifact:
        violations.append("No fenced Java code blocks found")
    
    # Check for file headers
    if "// File:" not in artifact:
        violations.append("Missing file headers (// File: ClassNameTest.java)")
    
    return violations


# ============================================================================
# Handoff Contract Registry (T1-T6)
# ============================================================================

HANDOFF_CONTRACTS: Dict[str, HandoffContract] = {
    "T1": HandoffContract(
        task_id="T1",
        producing_agent="T1_UseCaseModeler",
        receiving_agent="T2_UseCaseSpecifier",
        required_sections=["Requirements", "Actors", "Use Cases"],
        required_id_patterns={
            "FR": r'\bFR\d+\b',
            "NFR": r'\bNFR\d+\b',
            "UC": r'\bUC\d+\b'
        },
        forbidden_content=["TODO", "TBD", "[FILL THIS IN]", "PLACEHOLDER"],
        upstream_dependencies=[],
        validation_fn=validate_t1
    ),
    
    "T2": HandoffContract(
        task_id="T2",
        producing_agent="T2_UseCaseSpecifier",
        receiving_agent="T3_DomainModeler",
        required_sections=["Use Case Specifications", "System Operations"],
        required_id_patterns={
            "UC": r'\bUC\d+\b'
        },
        forbidden_content=["TODO", "TBD", "[FILL THIS IN]"],
        upstream_dependencies=["T1"],
        validation_fn=validate_t2
    ),
    
    "T3": HandoffContract(
        task_id="T3",
        producing_agent="T3_DomainModeler",
        receiving_agent="T4_DesignModeler",
        required_sections=["Domain Model", "Classes", "Associations"],
        required_id_patterns={},  # No strict ID requirements
        forbidden_content=["TODO", "TBD", "public", "private", "void"],  # No implementation
        upstream_dependencies=["T1", "T2"],
        validation_fn=validate_t3
    ),
    
    "T4": HandoffContract(
        task_id="T4",
        producing_agent="T4_DesignModeler",
        receiving_agent="T5_JavaImplementer",
        required_sections=["Sequence Diagrams", "Design Classes", "Operations"],
        required_id_patterns={},
        forbidden_content=["TODO", "TBD"],
        upstream_dependencies=["T3"],
        validation_fn=validate_t4
    ),
    
    "T5": HandoffContract(
        task_id="T5",
        producing_agent="T5_JavaImplementer",
        receiving_agent="T6_JUnitTester",
        required_sections=["```java", "// File:", "import ", "package "],
        required_id_patterns={},
        forbidden_content=["TODO", "FIXME", "UnsupportedOperationException"],
        upstream_dependencies=["T4"],
        validation_fn=validate_t5
    ),
    
    "T6": HandoffContract(
        task_id="T6",
        producing_agent="T6_JUnitTester",
        receiving_agent=None,  # Final task
        required_sections=["@Test", "import org.junit", "assert"],
        required_id_patterns={},
        forbidden_content=["TODO", "FIXME"],
        upstream_dependencies=["T5"],
        validation_fn=validate_t6
    )
}


# ============================================================================
# Utility Functions
# ============================================================================

def get_contract(task_id: str) -> HandoffContract | None:
    """Get the handoff contract for a task."""
    return HANDOFF_CONTRACTS.get(task_id)


def validate_handoff(task_id: str, artifact: str, artifacts: Dict[str, str]) -> List[str]:
    """Validate an artifact against its handoff contract.
    
    Args:
        task_id: Task identifier (T1, T2, etc.)
        artifact: The artifact to validate
        artifacts: All previously completed artifacts
        
    Returns:
        List of violation messages (empty if valid)
    """
    contract = get_contract(task_id)
    if not contract:
        return []  # No contract defined, accept by default
    
    return contract.validation_fn(artifact, artifacts)
