"""The nine-task SE lifecycle: agent personas, producer prompts, review rubrics.

Every string here is ported from the baseline repository's interactive
notebooks (hanbyul1/interactive_agents, ``*-individual-task-int-v6.ipynb``) so
that Configuration 1 replicates the baseline prompt-for-prompt. The baseline
duplicated these strings nine times per notebook and three times across
notebooks; here they are declared once as data and are shared, unchanged, by
all three configurations. Only the *model* behind each task differs between
configurations — which is exactly the independent variable under study.

Domain-specific text is injected through ``{system_description}`` only, never
by editing a prompt, so the two case studies are prompt-identical.
"""

from __future__ import annotations

import dataclasses

from . import validators


@dataclasses.dataclass(frozen=True)
class TaskSpec:
    """One lifecycle task: who produces it, from what, and how it is reviewed."""

    task_id: str
    name: str
    artifact_filename: str

    producer_role: str
    producer_goal: str
    producer_backstory: str

    reviewer_role: str
    reviewer_goal: str
    reviewer_backstory: str

    instructions: str            # producer prompt body
    expected_output: str
    review_criteria: str         # reviewer rubric (bullet list)
    review_reject_hint: str      # forced rejection message for empty/malformed output

    upstream: tuple[str, ...]    # task ids whose artifacts are context
    validator_key: str

    @property
    def validator(self):
        return validators.VALIDATORS[self.validator_key]


T1 = TaskSpec(
    task_id="T1",
    name="Requirements Identification",
    artifact_filename="T1_requirements.md",
    producer_role="Requirements Identification Expert",
    producer_goal=(
        "Identify and categorize precise, atomic, and clearly distinguished "
        "functional and non-functional system requirements based on provided "
        "system descriptions."
    ),
    producer_backstory=(
        "A highly analytical requirements specialist, experienced in defining "
        "explicit, atomic, and clearly categorized system requirements that "
        "accurately address both functional and non-functional system aspects, "
        "ensuring consistency and clarity."
    ),
    reviewer_role="Requirements Engineering Reviewer",
    reviewer_goal=(
        "Review identified requirements for clarity, completeness, correct "
        "categorization, and traceability to the provided system description. "
        "Provide specific, actionable feedback if any improvement is needed."
    ),
    reviewer_backstory=(
        "A meticulous requirements analyst renowned for ensuring that all system "
        "requirements are clear, actionable, uniquely identified, and fully cover "
        "the described system."
    ),
    instructions=(
        "### System Description\n"
        "{system_description}\n\n"
        "### Task\n"
        "Identify and categorize functional and non-functional requirements for the above system. "
        "Produce a structured text list with uniquely identified requirements, categorized as "
        "Functional Requirements (FR) and Non-Functional Requirements (NFR). "
        "Each requirement must have a unique ID (e.g., FR1, NFR1) and a clear description.\n"
        "\nGuidelines:\n"
        "- Functional requirements describe specific system actions (e.g., 'User can perform an action').\n"
        "- Non-functional requirements describe system qualities or constraints "
        "(e.g., 'System must ensure secure operations').\n"
        "- Use a clear, organized format, e.g.:\n"
        "  Functional Requirements:\n"
        "    FR1: User can perform an action with specified parameters.\n"
        "    FR2: User can view activity history.\n"
        "  Non-Functional Requirements:\n"
        "    NFR1: System must ensure secure operations.\n"
        "    NFR2: System response time must be under 2 seconds.\n"
        "Ensure all requirements are clear, traceable to the system description, and categorized "
        "appropriately.\n"
    ),
    expected_output=(
        "A structured text list of uniquely identified functional (FR) and non-functional (NFR) "
        "requirements, categorized by features and quality attributes, traceable to the system "
        "description."
    ),
    review_criteria=(
        "- All requirements are uniquely identified with IDs (e.g., FR1, NFR1).\n"
        "- Functional requirements (FR) are grouped by feature and describe specific system actions.\n"
        "- Non-functional requirements (NFR) are grouped by quality attribute and describe system "
        "qualities or constraints.\n"
        "- No requirement is ambiguous, overlapping, or missing.\n"
        "- All requirements are traceable to the system description.\n"
        "- The list is well-organized with clear categorization and concise language.\n"
    ),
    review_reject_hint=(
        "REJECTED: No valid requirements list provided. Output must be a structured text list "
        "with FR and NFR categories."
    ),
    upstream=(),
    validator_key="T1",
)

T2 = TaskSpec(
    task_id="T2",
    name="Use Case Modeling",
    artifact_filename="T2_use_case_model.md",
    producer_role="Use Case Modeling Expert",
    producer_goal=(
        "Develop comprehensive and clear use case models, accurately defining system boundaries, "
        "actors, use cases, and their logical interactions to ensure all requirements are "
        "effectively captured and represented."
    ),
    producer_backstory=(
        "An accomplished use case modeling expert known for meticulously creating use case diagrams "
        "that clearly illustrate complete system functionalities and actor interactions, accurately "
        "aligning them with system requirements."
    ),
    reviewer_role="Use Case Model Reviewer",
    reviewer_goal=(
        "Evaluate the use case model for clarity, completeness, and correct use of UML use case "
        "diagram notation. Provide detailed revision feedback if necessary."
    ),
    reviewer_backstory=(
        "A senior UML analyst with deep expertise in structuring use case diagrams for maximum "
        "clarity and traceability."
    ),
    instructions=(
        "Using the list of functional and non-functional requirements from the previous task, "
        "create a UML use case diagram for the system.\n"
        "Guidelines:\n"
        "- Draw the system boundary as a rectangle with the system name at the top.\n"
        "- Place actors outside the system boundary as stick figures, labeled with their role names.\n"
        "- Use cases are shown as ovals inside the system boundary, each with a unique ID and "
        "descriptive name (e.g., UC1, UC2).\n"
        "- Draw solid lines (associations) between actors and the use cases they interact with.\n"
        "- Depict <<include>> and <<extend>> relationships using dashed arrows labeled with the "
        "respective stereotype.\n"
        "- Ensure each use case is traceable to the requirements and all necessary actors, use "
        "cases, and relationships are included.\n"
        "- Output should be a clear, text-based representation in standard UML diagram format "
        "(PlantUML is acceptable).\n"
    ),
    expected_output=(
        "A UML use case model diagram in standard UML notation, depicting system boundaries, actor "
        "interactions, relationships, and uniquely identified use cases, consistent with the "
        "requirements."
    ),
    review_criteria=(
        "- System boundary is clearly shown and labeled.\n"
        "- All actors (primary and secondary) are identified as stick figures outside the system "
        "boundary and connected to relevant use cases with lines.\n"
        "- All system functionalities from requirements are captured as use cases with unique "
        "IDs/names, drawn as ovals inside the system boundary.\n"
        "- Association lines connect actors to use cases; <<include>> and <<extend>> relationships "
        "are used correctly and labeled appropriately if applicable.\n"
        "- Diagram is clear, uncluttered, and legible.\n"
        "- Use cases and actors are traceable to requirements.\n"
        "- Follows UML notation: actors as stick figures outside the system boundary (rectangle), "
        "use cases as ovals inside, associations as lines.\n"
    ),
    review_reject_hint=(
        "REJECTED: No valid use case model provided. Output must include a standard UML use case "
        "diagram with actors, use cases, and associations."
    ),
    upstream=("T1",),
    validator_key="T2",
)

T3 = TaskSpec(
    task_id="T3",
    name="Use Case Specification",
    artifact_filename="T3_use_case_spec.md",
    producer_role="Use Case Specification Specialist",
    producer_goal=(
        "Write detailed, clear, and logically structured use case specifications, accurately "
        "describing actor-system interactions, primary and alternative scenarios, and pre/post "
        "conditions for each identified use case."
    ),
    producer_backstory=(
        "A dedicated expert in use case specification with substantial experience producing "
        "systematic, clear, and structured documentation of interactions and scenarios, effectively "
        "bridging the gap between analysis and detailed system design."
    ),
    reviewer_role="Use Case Specification Reviewer",
    reviewer_goal=(
        "Evaluate use case specifications for structure, completeness, and clarity. Give feedback "
        "for improvement if any aspect is lacking."
    ),
    reviewer_backstory=(
        "A use case documentation specialist with a keen eye for completeness and systematic "
        "scenario description."
    ),
    instructions=(
        "Using the use case model from the previous task, develop detailed use case specifications "
        "for each identified use case in the system.\n"
        "Guidelines:\n"
        "- Each specification must include: Use Case ID (e.g., UC1), Use Case Name, Primary Actor, "
        "Preconditions, Postconditions, Main Flow, and Alternative Flows.\n"
        "- Primary Actor identifies the main user or system interacting with the use case.\n"
        "- Preconditions and Postconditions describe the system state before and after the use case.\n"
        "- Main Flow outlines the primary scenario of actor-system interactions in clear, numbered "
        "steps.\n"
        "- Alternative Flows describe deviations, errors, or alternate scenarios in numbered steps.\n"
        "- Use a clear, structured text format, for example:\n"
        "  Use Case ID: UC1\n"
        "  Use Case Name: Perform Action\n"
        "  Primary Actor: User\n"
        "  Preconditions: User is authenticated; system is in a valid state.\n"
        "  Postconditions: Action is completed; system state is updated.\n"
        "  Main Flow:\n"
        "    1. User initiates an action with specified parameters.\n"
        "    2. System validates the action.\n"
        "    3. System updates the relevant data.\n"
        "  Alternative Flows:\n"
        "    A1: Invalid parameters\n"
        "      1. System displays error message.\n"
        "      2. Use case ends.\n"
        "- Ensure all specifications are clear, uniquely identified, fully traceable to the use case "
        "model, and cover all required sections.\n"
    ),
    expected_output=(
        "A structured text document of detailed use case specifications, including Use Case ID, "
        "Name, Primary Actor, Preconditions, Postconditions, Main Flow, and Alternative Flows for "
        "each use case, consistent with the use case model."
    ),
    review_criteria=(
        "- Each use case has a unique ID (e.g., UC1) and descriptive name.\n"
        "- Each specification includes Primary Actor, Preconditions, Postconditions, Main Flow, and "
        "Alternative Flows.\n"
        "- Main Flow and Alternative Flows are detailed with step-by-step actor-system interactions.\n"
        "- Preconditions and Postconditions are clear, realistic, and reflect system state changes.\n"
        "- Specifications are consistent with the use case model and traceable to its use cases.\n"
        "- The document is well-organized, unambiguous, and complete.\n"
    ),
    review_reject_hint=(
        "REJECTED: No valid use case specification provided. Output must be a structured text "
        "document with required sections."
    ),
    upstream=("T2",),
    validator_key="T3",
)

T4 = TaskSpec(
    task_id="T4",
    name="Domain Modeling",
    artifact_filename="T4_domain_model.md",
    producer_role="Domain Model Specialist",
    producer_goal=(
        "Create precise and concise domain models clearly representing meaningful domain concepts, "
        "relationships, multiplicities, and attributes based on detailed use case specifications, "
        "without introducing design-specific decisions."
    ),
    producer_backstory=(
        "A proficient domain modeling specialist with deep expertise in translating use case "
        "specifications into clear domain representations, accurately modeling real-world concepts "
        "and their interrelations while maintaining abstraction suitable for early system modeling "
        "phases."
    ),
    reviewer_role="Domain Modeling Reviewer",
    reviewer_goal=(
        "Review the domain model for correctness, completeness, and clarity. If issues exist, "
        "return specific feedback for revision; otherwise, explicitly state approval."
    ),
    reviewer_backstory=(
        "An experienced reviewer specializing in evaluating domain models for accuracy, alignment "
        "with requirements, and modeling best practices."
    ),
    instructions=(
        "Based on the detailed use case specifications from the previous task, create a clear and "
        "concise domain model for the system.\n"
        "Guidelines:\n"
        "- Identify domain concepts (classes) from nouns in the use case specifications representing "
        "core entities.\n"
        "- Represent each class as a labeled rectangle, listing relevant attributes inside (simple "
        "nouns only, no data types, visibility, or methods).\n"
        "- Show relationships (associations) between classes as lines, with multiplicity labels "
        "(e.g., '1', '0..*') as needed.\n"
        "- Use only standard UML class diagram notation.\n"
        "- Do NOT include design-specific details such as visibility, navigability, data types, "
        "methods, or annotations.\n"
        "- Output must be a clear UML class diagram. If graphical drawing is not possible, provide a "
        "well-labeled PlantUML or ASCII-art UML class diagram.\n"
    ),
    expected_output=(
        "A UML domain model diagram in standard UML class diagram notation, accurately showing "
        "classes, attributes, associations, and multiplicities, with no design-level details, and "
        "consistent with the use case specifications."
    ),
    review_criteria=(
        "- All core domain concepts (classes) from the use case specifications are shown as labeled "
        "rectangles.\n"
        "- Each class lists relevant attributes as simple nouns, with no data types, visibility, or "
        "operations.\n"
        "- Relationships are clearly depicted as association lines, with correct multiplicities "
        "(e.g., '1', '0..*'), and no navigability or design specifics.\n"
        "- The model avoids design-level elements (no methods, no data types, no annotations).\n"
        "- The model is clear, concise, and traceable to the use case specifications.\n"
        "- Follows standard UML: rectangles for classes/attributes, association lines, multiplicity "
        "labels.\n"
    ),
    review_reject_hint=(
        "REJECTED: No valid domain model provided. Output must be a UML class diagram with classes, "
        "attributes, and associations."
    ),
    upstream=("T3",),
    validator_key="T4",
)

T5 = TaskSpec(
    task_id="T5",
    name="System Operation Identification",
    artifact_filename="T5_system_operations.md",
    producer_role="System Operations Specialist",
    producer_goal=(
        "Identify and define clear and accurate system operations, providing correct operation "
        "signatures with specified parameters and return types, derived systematically from use "
        "case specifications."
    ),
    producer_backstory=(
        "A highly skilled system operations analyst, expert at extracting clear operation "
        "definitions from use case details, ensuring precision in operation signatures, parameter "
        "definitions, and expected outcomes to effectively guide system design and implementation "
        "phases."
    ),
    reviewer_role="System Operations Reviewer",
    reviewer_goal=(
        "Review the system operations list for accuracy, completeness, and consistency with the use "
        "case specifications. Provide revision feedback if needed, or approve if correct."
    ),
    reviewer_backstory=(
        "A senior analyst ensuring all system operations accurately reflect user actions and "
        "requirements."
    ),
    instructions=(
        "Using the detailed use case specifications from the previous task, identify system "
        "operations for the system.\n"
        "Guidelines:\n"
        "- Derive operations from user-initiated actions described in the main and alternative flows "
        "of the use case specifications.\n"
        "- For each operation, provide a signature in the format: "
        "operationName(parameter1: parameterType, ...): returnType.\n"
        "- Clearly specify all parameter types and return types.\n"
        "- Exclude system responses; focus only on actions initiated by users.\n"
        "- Use a clear, structured text list format, for example:\n"
        "  System Operations:\n"
        "    - performAction(value: double): boolean\n"
        "    - viewHistory(): List<Record>\n"
        "- Ensure all operations are clear, properly named, traceable to the use case "
        "specifications, and include accurate signatures with types.\n"
    ),
    expected_output=(
        "A structured text list of system operations with accurate signatures "
        "(operationName(parameter1: type, ...): returnType), derived from user actions in the use "
        "case specifications."
    ),
    review_criteria=(
        "- All operations are derived from user-initiated actions in the use case specifications' "
        "main and alternative flows.\n"
        "- Each operation has a correct signature (operationName(parameter1: type, ...): returnType) "
        "with clear parameter and return types.\n"
        "- All user-initiated actions are covered; no system responses are included as operations.\n"
        "- The list is free of ambiguity, design-specific elements, and consistent with the use case "
        "specifications.\n"
        "- The list is well-organized and traceable to the use case specifications.\n"
    ),
    review_reject_hint=(
        "REJECTED: No valid system operations list provided. Output must be a structured text list "
        "with operation signatures."
    ),
    upstream=("T3",),
    validator_key="T5",
)

T6 = TaskSpec(
    task_id="T6",
    name="Design Sequence Diagrams",
    artifact_filename="T6_sequence_diagrams.md",
    producer_role="Sequence Diagram Specialist",
    producer_goal=(
        "Develop detailed, logical, and accurate design sequence diagrams that precisely depict "
        "object interactions, message flows, and collaborations to successfully realize identified "
        "system operations."
    ),
    producer_backstory=(
        "An expert sequence diagram designer skilled in accurately modeling object lifelines, "
        "interactions, and messaging sequences to effectively illustrate logical workflows and "
        "operational fulfillment within software systems."
    ),
    reviewer_role="Sequence Diagram Reviewer",
    reviewer_goal=(
        "Review the sequence diagrams for correct representation of object interactions and "
        "operational logic. Provide revision feedback if needed, or approve if correct."
    ),
    reviewer_backstory=(
        "A methodical diagram reviewer specializing in ensuring the accuracy of object interactions "
        "and message flows in sequence diagrams."
    ),
    instructions=(
        "Using the system operations and domain model from previous tasks, create a UML sequence "
        "diagram for each system operation.\n"
        "Guidelines:\n"
        "- For each system operation, draw a sequence diagram that includes:\n"
        "  * The primary actor (stick figure, outside the system), sending the initial message "
        "(found message arrow) to the first system object.\n"
        "  * Lifelines for participating objects (rectangles with underlined object names), based on "
        "domain model classes, with vertical dashed lines.\n"
        "  * Messages as solid arrows labeled with operation/method names.\n"
        "  * Return messages as dashed arrows labeled with return values, if applicable.\n"
        "- Only objects derived from domain model classes should appear as lifelines.\n"
        "- Use standard UML sequence diagram notation only (PlantUML is acceptable).\n"
        "- Output may be PlantUML; if not possible, provide a clearly labeled ASCII-art UML sequence "
        "diagram.\n"
    ),
    expected_output=(
        "A standard UML sequence diagram set, showing object lifelines, message flows, and "
        "collaborations for each system operation."
    ),
    review_criteria=(
        "- Each system operation is represented by a corresponding sequence diagram with an initial "
        "found message from the primary actor.\n"
        "- Lifelines are objects based on domain model classes, each with a vertical dashed line.\n"
        "- Messages are shown as solid arrows labeled with method calls; return messages as dashed "
        "arrows, labeled where appropriate.\n"
        "- External actors are not lifelines; actor-initiated operations use found messages.\n"
        "- Diagrams follow standard UML sequence conventions.\n"
        "- Diagrams are complete, clear, and consistent with the system operations and domain model.\n"
    ),
    review_reject_hint=(
        "REJECTED: No valid sequence diagram provided. Output must be a standard UML diagram "
        "(PlantUML or ASCII-art) with lifelines and message flows."
    ),
    upstream=("T4", "T5"),
    validator_key="T6",
)

T7 = TaskSpec(
    task_id="T7",
    name="Design Class Diagram",
    artifact_filename="T7_design_class_diagram.md",
    producer_role="Design Class Diagram Specialist",
    producer_goal=(
        "Create coherent and comprehensive design class diagrams, clearly defining classes, "
        "attributes, operations, relationships, navigabilities, visibilities, data types, and "
        "adhering strictly to design principles such as encapsulation and cohesion."
    ),
    producer_backstory=(
        "A highly experienced class diagram specialist known for systematically translating domain "
        "and sequence diagrams into robust, maintainable class structures, skillfully applying "
        "software design best practices and ensuring structural clarity."
    ),
    reviewer_role="Class Diagram Reviewer",
    reviewer_goal=(
        "Review the design class diagram for correct structure, relationships, and adherence to "
        "design principles. Provide detailed revision feedback or approve as appropriate."
    ),
    reviewer_backstory=(
        "A class diagram reviewer with deep experience in design principles and structural "
        "consistency."
    ),
    instructions=(
        "Using the domain model and sequence diagrams from previous tasks, develop a UML design "
        "class diagram for the system.\n"
        "Guidelines:\n"
        "- Include classes as rectangles with three compartments: class name, attributes, and "
        "operations.\n"
        "- Specify attributes with visibility (+ for public, - for private) and data types "
        "(e.g., -balance: double).\n"
        "- Define operations in classes based on message exchanges in sequence diagrams. Each "
        "operation must have visibility, parameter types, and return types "
        "(e.g., +performAction(value: double): boolean).\n"
        "- Base classes and their attributes on the domain model, refining with types and visibility "
        "as needed.\n"
        "- Show relationships (association lines) between classes, with navigability arrows and "
        "labeled multiplicities, consistent with the sequence diagram interactions.\n"
        "- Use only standard UML class diagram notation (PlantUML is acceptable).\n"
    ),
    expected_output=(
        "A UML design class diagram showing classes with three compartments, attributes with types "
        "and visibility, operations with signatures and visibility, relationships, navigabilities, "
        "and multiplicities, consistent with the domain model and sequence diagrams."
    ),
    review_criteria=(
        "- Classes, attributes (with types and visibility), and operations (with signatures and "
        "visibility) are consistent with the domain model and sequence diagrams.\n"
        "- Relationships show correct navigability, multiplicity, and use standard UML notation.\n"
        "- Operations are assigned to the correct classes based on sequence diagram message flows.\n"
        "- Visibility indicators (+ public, - private) and data types are included for attributes "
        "and operations.\n"
        "- Diagram follows encapsulation and cohesion principles.\n"
        "- No missing, ambiguous, or incorrect elements.\n"
    ),
    review_reject_hint=(
        "REJECTED: No valid design class diagram provided. Output must be a UML class diagram with "
        "classes, attributes, operations, and relationships."
    ),
    upstream=("T4", "T6"),
    validator_key="T7",
)

T8 = TaskSpec(
    task_id="T8",
    name="Implementation (Java)",
    artifact_filename="T8_implementation.md",
    producer_role="Implementation Specialist",
    producer_goal=(
        "Develop robust and accurate software implementations strictly aligned with specified "
        "design class and sequence diagrams, ensuring adherence to defined method signatures, "
        "relationships, object interactions, visibility rules, and logical algorithms."
    ),
    producer_backstory=(
        "An accomplished software implementation specialist with extensive experience translating "
        "detailed design diagrams into syntactically correct, logically structured, and robust Java "
        "code, committed to precise implementation, secure application structures, and adherence to "
        "designed specifications."
    ),
    reviewer_role="Implementation Reviewer",
    reviewer_goal=(
        "Assess software implementation for correctness, alignment with design diagrams, and code "
        "quality. Give precise, actionable revision feedback as needed."
    ),
    reviewer_backstory=(
        "A seasoned software architect and code reviewer with a reputation for ensuring "
        "implementations match design and are robust, maintainable, and error-free."
    ),
    instructions=(
        "Using the design class diagram and sequence diagrams from previous tasks, develop a robust "
        "Java implementation for the system. Code must be syntactically correct, with classes "
        "structured appropriately (constructors, setters, getters) and methods strictly aligned with "
        "design signatures, algorithms, and relationships.\n"
        "Guidelines:\n"
        "- Reflect the class structure, attributes, methods, and relationships (e.g., associations, "
        "compositions) from the design class diagram.\n"
        "- Implement behaviors (method logic) as specified in the sequence diagrams, ensuring "
        "message flows are accurately coded.\n"
        "- Use proper Java syntax, including visibility (public, private), data types, and method "
        "signatures.\n"
        "- Follow Java coding conventions (camelCase for methods, PascalCase for classes).\n"
        "- Emit every class in a separate ```java fenced code block, and begin each block with a "
        "comment naming its file, e.g. `// File: Student.java`. Put every class in the package "
        "`{java_package}`.\n"
        "- Do not use any third-party library; only the Java standard library is available.\n"
        "- Produce complete, compilable code: no `...`, no `TODO`, no omitted method bodies.\n"
    ),
    expected_output=(
        "A syntactically correct, compilable Java implementation with classes, attributes, methods, "
        "and relationships aligned with the design class and sequence diagrams, each class in its "
        "own fenced java code block with a `// File: <Name>.java` header."
    ),
    review_criteria=(
        "- Code structure (classes, attributes, methods, relationships) precisely matches the design "
        "class and sequence diagrams.\n"
        "- Method signatures, parameters, visibility, and data types reflect the design class "
        "diagram.\n"
        "- Object interactions and algorithms align with the sequence diagrams.\n"
        "- Code is syntactically correct, free of logical errors, and follows Java conventions.\n"
        "- Constructors, getters, setters, and encapsulation are properly implemented.\n"
        "- Class relationships (composition, inheritance, association) are correctly implemented.\n"
        "- Every class appears in its own fenced java block with a `// File: <Name>.java` header and "
        "no placeholder or omitted bodies.\n"
    ),
    review_reject_hint=(
        "REJECTED: No valid Java implementation provided. Output must be syntactically correct Java "
        "code with classes, methods, and relationships."
    ),
    upstream=("T6", "T7"),
    validator_key="T8",
)

T9 = TaskSpec(
    task_id="T9",
    name="Testing (JUnit 5)",
    artifact_filename="T9_test_suite.md",
    producer_role="Testing Expert",
    producer_goal=(
        "Execute thorough and comprehensive software testing, including unit, integration, and "
        "system tests, ensuring full alignment with implementation requirements, accurate object "
        "interactions, and system behavior correctness."
    ),
    producer_backstory=(
        "A meticulous testing professional with significant expertise in designing, structuring, and "
        "executing detailed test scenarios across multiple levels — unit, integration, and system — "
        "consistently ensuring system reliability, functionality accuracy, and validation of "
        "specified input and output criteria."
    ),
    reviewer_role="Test Suite Reviewer",
    reviewer_goal=(
        "Check the thoroughness, clarity, and structure of the provided test suite, ensuring full "
        "coverage and best practices."
    ),
    reviewer_backstory=(
        "A veteran software tester specializing in test completeness, clarity, and systematic "
        "validation."
    ),
    instructions=(
        "Based on the Java implementation from the previous task, develop a comprehensive JUnit 5 "
        "test suite for the system.\n"
        "Guidelines:\n"
        "- Include unit tests for all public methods in all classes.\n"
        "- Add integration tests for class interactions, targeting key flows and collaborations as "
        "depicted in the sequence diagrams.\n"
        "- Include system tests covering complete use case scenarios, validating full operational "
        "flows against requirements and use case specifications.\n"
        "- Use JUnit 5 annotations (@Test, @BeforeEach, @AfterEach) as appropriate.\n"
        "- Use clear, structured assertions (assertEquals, assertTrue, assertFalse, "
        "assertThrows).\n"
        "- Only call constructors and methods that actually exist in the implementation above; do "
        "not invent APIs.\n"
        "- Emit every test class in a separate ```java fenced code block beginning with "
        "`// File: <Name>Test.java`, in package `{java_package}`, importing "
        "`org.junit.jupiter.api.*` and `static org.junit.jupiter.api.Assertions.*`.\n"
        "- Produce complete, compilable test code: no `...`, no `TODO`.\n"
    ),
    expected_output=(
        "A comprehensive, compilable JUnit 5 test suite with unit, integration, and system tests, "
        "clear assertions, proper setup/teardown, and alignment with the Java implementation."
    ),
    review_criteria=(
        "- Unit tests cover all public methods in all classes from the implementation.\n"
        "- Integration tests validate key class and method interactions as depicted in sequence "
        "diagrams.\n"
        "- System tests exercise complete use case scenarios and requirements.\n"
        "- Assertions are clear, logically structured, and validate expected behavior.\n"
        "- Tests include proper setup (@BeforeEach) and teardown (@AfterEach) routines where needed.\n"
        "- Test cases are readable, maintainable, and follow JUnit 5 conventions.\n"
        "- Tests only reference constructors and methods that exist in the implementation.\n"
    ),
    review_reject_hint=(
        "REJECTED: No valid JUnit 5 test suite provided. Output must be syntactically correct with "
        "unit, integration, and system tests."
    ),
    upstream=("T8",),
    validator_key="T9",
)

TASKS: dict[str, TaskSpec] = {t.task_id: t for t in (T1, T2, T3, T4, T5, T6, T7, T8, T9)}
TASK_ORDER = ["T1", "T2", "T3", "T4", "T5", "T6", "T7", "T8", "T9"]


# ---------------------------------------------------------------------------
# Six-task lifecycle (new experiment: C1–C4 with consolidated pipeline)
# ---------------------------------------------------------------------------
#
# T1  Requirements Analysis + Use Case Modeling   ← system_description
# T2  Use Case Specification                      ← T1 artifact
# T3  Domain Modeling                             ← T2 artifact
# T4  Design Modeling (seq diagrams + design cls) ← T3 artifact
# T5  Java Implementation                         ← T4 artifact
# T6  JUnit 5 Testing                             ← T5 artifact

S1 = TaskSpec(
    task_id="T1",
    name="Use Case Modeling",
    artifact_filename="T1_use_case_model.md",
    producer_role="Requirements and Use Case Modeling Expert",
    producer_goal=(
        "Extract atomic functional and non-functional requirements with unique FR/NFR "
        "identifiers, identify all actors and use cases, and represent the system boundary, "
        "actors, use cases, and their associations (including <<include>> and <<extend>>) "
        "in a UML use-case diagram."
    ),
    producer_backstory=(
        "An accomplished requirements analyst and UML expert who creates comprehensive "
        "use case models that accurately capture system requirements, actors, and their "
        "interactions in a single well-structured document."
    ),
    reviewer_role="Use Case Model Reviewer",
    reviewer_goal=(
        "Review the use case model for completeness of FR/NFR coverage, correct UML "
        "notation, identified actors, and traceability to the system description. "
        "Provide specific, actionable feedback if anything is missing."
    ),
    reviewer_backstory=(
        "A senior UML analyst renowned for ensuring that every requirement is captured "
        "and every actor-use-case relationship is correctly represented."
    ),
    instructions=(
        "### System Description\n"
        "{system_description}\n\n"
        "### Task\n"
        "Produce a single document that covers both requirements analysis and use case modeling "
        "for the system described above.\n\n"
        "**Part 1 — Requirements Analysis**\n"
        "- Identify all functional requirements (FR1, FR2, ...) and non-functional requirements "
        "(NFR1, NFR2, ...) from the system description.\n"
        "- Each requirement must have a unique ID and a clear, atomic description.\n"
        "- Functional requirements describe specific system actions; non-functional requirements "
        "describe quality attributes or constraints.\n\n"
        "**Part 2 — Use Case Modeling**\n"
        "- Identify all actors (external entities interacting with the system).\n"
        "- Identify all use cases (system functionalities from actor perspectives) and assign "
        "each a unique ID (UC1, UC2, ...).\n"
        "- Draw the system boundary, place actors outside it, and use cases inside it.\n"
        "- Show associations between actors and use cases, and use <<include>> for mandatory "
        "sub-functionality and <<extend>> for optional extensions where appropriate.\n"
        "- Represent the diagram in standard UML use-case notation (PlantUML is acceptable).\n\n"
        "**Output format**\n"
        "  Functional Requirements:\n"
        "    FR1: ...\n"
        "  Non-Functional Requirements:\n"
        "    NFR1: ...\n"
        "  Actors:\n"
        "    - Actor1: description\n"
        "  Use Cases:\n"
        "    - UC1: Name (description)\n"
        "  UML Use Case Diagram (PlantUML):\n"
        "    @startuml\n"
        "    left to right direction\n"
        "    actor Student\n"
        "    rectangle System\n"
        "    Student --> (Register for Course)\n"
        "    @enduml\n"
    ),
    expected_output=(
        "A structured document with FR/NFR lists, actors, use cases with IDs, "
        "and a complete UML use-case diagram in PlantUML notation."
    ),
    review_criteria=(
        "- All functional and non-functional requirements are extracted and uniquely identified.\n"
        "- All actors are identified with clear descriptions.\n"
        "- All use cases are identified with unique IDs and traceable to requirements.\n"
        "- UML diagram uses correct notation (system boundary, actors outside, use cases inside).\n"
        "- <<include>> and <<extend>> relationships are used correctly where applicable.\n"
        "- No requirements, actors, or use cases are missing or ambiguous.\n"
    ),
    review_reject_hint=(
        "REJECTED: Incomplete use case model. Must include FR/NFR lists, actors, use cases "
        "with IDs, and a valid UML use-case diagram."
    ),
    upstream=(),
    validator_key="six_T1",
)

S2 = TaskSpec(
    task_id="T2",
    name="Use Case Specification",
    artifact_filename="T2_use_case_spec.md",
    producer_role="Use Case Specification Expert",
    producer_goal=(
        "Write detailed specifications for every use case, covering actors, preconditions, "
        "postconditions, main flows, and alternative flows. Derive user-initiated system "
        "operations from the flows and define their parameter and return types."
    ),
    producer_backstory=(
        "A meticulous requirements analyst known for producing complete, precise use case "
        "specifications that serve as the foundation for domain and design modeling."
    ),
    reviewer_role="Use Case Specification Reviewer",
    reviewer_goal=(
        "Evaluate use case specifications for completeness, consistency with the use case "
        "model, and correct identification of system operations. Provide detailed feedback "
        "if anything is missing."
    ),
    reviewer_backstory=(
        "A senior systems analyst with extensive experience validating use case specifications "
        "for clarity, completeness, and traceability."
    ),
    instructions=(
        "Using the use case model from the previous task (provided below), write a detailed "
        "specification for every use case identified in that model.\n\n"
        "For each use case include:\n"
        "1. Use Case ID and Name (matching the model)\n"
        "2. Actors involved\n"
        "3. Preconditions (system state before execution)\n"
        "4. Postconditions (system state after successful execution)\n"
        "5. Main Flow (numbered steps)\n"
        "6. Alternative Flows (referencing the step they branch from, e.g. '3a: If...')\n"
        "7. System Operations derived from the flows — format: "
        "operationName(param1: Type, ...): ReturnType\n\n"
        "Guidelines:\n"
        "- Every use case from the model must have a complete specification.\n"
        "- System operations capture only user-initiated actions, not system responses.\n"
        "- Use clear, consistent terminology throughout.\n"
    ),
    expected_output=(
        "A complete set of use case specifications, one per use case, with actors, "
        "preconditions, postconditions, numbered flows, alternative flows, and all "
        "derived system operations with typed signatures."
    ),
    review_criteria=(
        "- Every use case from T1 has a detailed specification.\n"
        "- Each specification includes actors, preconditions, postconditions, main flow, "
        "and alternative flows.\n"
        "- Main flows are numbered; alternative flows reference the branching step.\n"
        "- System operations are clearly identified with parameters and return types.\n"
        "- No ambiguity or inconsistency with the use case model.\n"
        "- Terminology is consistent across all specifications.\n"
    ),
    review_reject_hint=(
        "REJECTED: Incomplete or missing use case specifications. Every use case must have "
        "actors, preconditions, postconditions, flows, and system operations."
    ),
    upstream=("T1",),
    validator_key="six_T2",
)

S3 = TaskSpec(
    task_id="T3",
    name="Domain Modeling",
    artifact_filename="T3_domain_model.md",
    producer_role="Domain Modeling Expert",
    producer_goal=(
        "Identify domain classes, attributes, associations, and multiplicities from the "
        "use case specifications without introducing any implementation-level details. "
        "Produce a conceptual UML class diagram."
    ),
    producer_backstory=(
        "An expert in object-oriented analysis skilled at extracting conceptual domain "
        "models from use case specifications and representing them as clear UML class "
        "diagrams at the right level of abstraction."
    ),
    reviewer_role="Domain Model Reviewer",
    reviewer_goal=(
        "Review the domain model for completeness, correct UML notation, appropriate "
        "abstraction level (no implementation details), and consistency with the use case "
        "specifications. Provide specific feedback if anything is wrong."
    ),
    reviewer_backstory=(
        "A senior OO analyst with deep knowledge of domain-driven design and UML, ensuring "
        "domain models remain conceptual and implementation-independent."
    ),
    instructions=(
        "Based on the use case specifications from the previous task (provided below), "
        "create a conceptual UML class diagram representing the domain model.\n\n"
        "Steps:\n"
        "1. Identify domain classes from nouns in the use case specifications "
        "(e.g., Student, Course, Registration).\n"
        "2. List attributes for each class using simple names only — no data types, "
        "no visibility modifiers, no methods.\n"
        "3. Identify associations between classes and specify multiplicities "
        "(e.g., 1, 0..1, 1..*, 0..*).\n"
        "4. Use association names or role names where helpful.\n"
        "5. Represent the domain model as a UML class diagram (PlantUML is acceptable).\n\n"
        "Guidelines:\n"
        "- Do NOT include methods, constructors, visibility modifiers, or getters/setters.\n"
        "- Do NOT introduce implementation classes (List, Map, database tables, etc.).\n"
        "- Use composition or aggregation only when semantically justified.\n\n"
        "Output format:\n"
        "  Domain Classes:\n"
        "    - ClassName: attribute1, attribute2\n"
        "  Associations:\n"
        "    - ClassA association-name ClassB (multiplicity)\n"
        "  UML Domain Model (PlantUML):\n"
        "    @startuml\n"
        "    class Student\n"
        "    class Course\n"
        "    Student -- Course : enrolls in\n"
        "    @enduml\n"
    ),
    expected_output=(
        "A conceptual domain model with domain classes and their attributes (no types, no "
        "methods), associations with multiplicities, and a UML class diagram in PlantUML "
        "notation — no implementation details."
    ),
    review_criteria=(
        "- All domain classes are identified from the use case specifications.\n"
        "- Attributes are listed as simple names with no types, visibility, or methods.\n"
        "- Associations and multiplicities are correct and semantically meaningful.\n"
        "- No methods, constructors, or visibility modifiers are present.\n"
        "- PlantUML notation is correct.\n"
        "- The model is traceable to the use case specifications.\n"
    ),
    review_reject_hint=(
        "REJECTED: Invalid or incomplete domain model. Must be a conceptual UML class diagram "
        "with classes, attributes, and associations — no implementation details."
    ),
    upstream=("T2",),
    validator_key="six_T3",
)

S4 = TaskSpec(
    task_id="T4",
    name="Design Modeling",
    artifact_filename="T4_design_model.md",
    producer_role="Design Modeling Expert",
    producer_goal=(
        "Model object lifelines, method calls, message order, and return flows for each "
        "system operation as UML sequence diagrams, then transform the domain model into "
        "an implementation-oriented design class diagram with typed attributes, operations, "
        "visibility modifiers, relationships, and navigability."
    ),
    producer_backstory=(
        "A skilled software designer expert in creating detailed UML sequence diagrams and "
        "design class diagrams that bridge conceptual analysis models and executable code."
    ),
    reviewer_role="Design Model Reviewer",
    reviewer_goal=(
        "Review the design model for completeness, correct UML notation, full coverage of "
        "all system operations, and readiness for implementation. Provide specific feedback "
        "on any missing or incorrect elements."
    ),
    reviewer_backstory=(
        "A senior software architect experienced in validating design models for correctness, "
        "completeness, and direct implementability in object-oriented systems."
    ),
    instructions=(
        "Using the domain model from the previous task (provided below), produce a complete "
        "design model in two parts.\n\n"
        "**Part 1 — UML Sequence Diagrams**\n"
        "For each system operation identified in T2, create a sequence diagram showing:\n"
        "- Object lifelines (instances of domain classes)\n"
        "- Method calls (messages) with labels in the correct order\n"
        "- Return flows (dashed arrows with return values where applicable)\n"
        "- Control structures (alt, opt, loop UML fragments where needed)\n"
        "Use PlantUML notation for all sequence diagrams.\n\n"
        "**Part 2 — Design Class Diagram**\n"
        "Refine the domain model into a design class diagram by adding:\n"
        "- Visibility modifiers (+ public, - private, # protected)\n"
        "- Typed attributes (e.g., -studentID: String)\n"
        "- Method signatures derived from the sequence diagrams "
        "(e.g., +registerForCourse(courseID: String): boolean)\n"
        "- Constructors, getters, and setters\n"
        "- Navigability arrows on associations\n"
        "- Collection types where appropriate (List, Set, Map)\n"
        "Use PlantUML notation for the design class diagram.\n\n"
        "Guidelines:\n"
        "- Every system operation from T2 must have a corresponding sequence diagram.\n"
        "- Design classes must include constructors and all methods visible in the diagrams.\n"
        "- Use Java-compatible type notation (String, int, boolean, List, etc.).\n"
    ),
    expected_output=(
        "A complete design model containing: (1) a UML sequence diagram for every system "
        "operation, and (2) a refined design class diagram with visibility, typed attributes, "
        "full method signatures, navigability, and collection types — all in PlantUML notation."
    ),
    review_criteria=(
        "- Every system operation from T2 has a sequence diagram.\n"
        "- Sequence diagrams show correct message flow, object lifelines, and return values.\n"
        "- Design class diagram includes all classes from T3 plus full implementation details.\n"
        "- All attributes have visibility modifiers and types.\n"
        "- All methods have visibility, parameters, and return types.\n"
        "- PlantUML syntax is correct for both diagram types.\n"
        "- The design is fully traceable to the domain model and system operations.\n"
    ),
    review_reject_hint=(
        "REJECTED: Incomplete or invalid design model. Must include sequence diagrams for "
        "all system operations and a complete design class diagram with visibility and methods."
    ),
    upstream=("T3",),
    validator_key="six_T4",
)

S5 = TaskSpec(
    task_id="T5",
    name="Java Implementation",
    artifact_filename="T5_implementation.md",
    producer_role="Java Implementation Expert",
    producer_goal=(
        "Generate complete, compilable Java classes that faithfully implement every class, "
        "attribute, method signature, relationship, and interaction specified in the design "
        "model. No stubs, no TODOs, no omitted method bodies."
    ),
    producer_backstory=(
        "An experienced Java developer skilled in translating UML design models into clean, "
        "compilable, well-structured Java code that exactly implements all design decisions "
        "using only the Java standard library."
    ),
    reviewer_role="Java Code Reviewer",
    reviewer_goal=(
        "Review the Java implementation for completeness, correctness, compilability, and "
        "fidelity to the design model. Every class, method, and relationship must be "
        "correctly implemented with complete logic."
    ),
    reviewer_backstory=(
        "A senior Java developer and code reviewer with deep expertise in object-oriented "
        "implementation and design-to-code traceability."
    ),
    instructions=(
        "Using the design model from the previous task (provided below), implement all "
        "classes as complete, compilable Java code.\n\n"
        "Requirements:\n"
        "1. One Java class per fenced code block.\n"
        "2. Begin each block with a comment: // File: ClassName.java\n"
        "3. Place every class in the package `{java_package}`.\n"
        "4. Include all attributes with correct visibility and types.\n"
        "5. Include all constructors.\n"
        "6. Include all getters and setters.\n"
        "7. Implement all business methods with complete logic — no stubs, no '...', "
        "no TODO comments.\n"
        "8. Implement associations as object references "
        "(e.g., List<Course> for a 0..* relationship).\n"
        "9. Include all necessary imports (only java.util.* and java.lang are available).\n"
        "10. Follow Java conventions: PascalCase for classes, camelCase for methods.\n\n"
        "Guidelines:\n"
        "- Follow the design model exactly; do not add or remove classes or methods.\n"
        "- Do NOT use external libraries — only the Java standard library.\n"
        "- Ensure the code compiles without errors.\n"
    ),
    expected_output=(
        "Complete, compilable Java implementation of all design classes, each in its own "
        "fenced java block with a '// File: ClassName.java' header, correct package, full "
        "method bodies, and all necessary imports."
    ),
    review_criteria=(
        "- All classes from the design model are implemented.\n"
        "- All attributes have correct visibility, types, and initialization.\n"
        "- All constructors are present and correct.\n"
        "- All getters and setters are present.\n"
        "- All business methods are fully implemented (no stubs or empty bodies).\n"
        "- Associations are implemented as object references with correct collection types.\n"
        "- All necessary imports are included.\n"
        "- Every class is in its own fenced java block with a '// File: ClassName.java' header.\n"
        "- The code is syntactically correct and should compile without errors.\n"
    ),
    review_reject_hint=(
        "REJECTED: Incomplete or non-compilable Java code. All classes must be fully "
        "implemented with complete method bodies in separate fenced java blocks."
    ),
    upstream=("T4",),
    validator_key="six_T5",
)

S6 = TaskSpec(
    task_id="T6",
    name="JUnit 5 Testing",
    artifact_filename="T6_tests.md",
    producer_role="JUnit Test Engineer",
    producer_goal=(
        "Generate a comprehensive, compilable JUnit 5 test suite covering unit, integration, "
        "and system tests. Use only constructors and methods that actually exist in the "
        "implementation — never invent APIs."
    ),
    producer_backstory=(
        "A skilled test automation engineer with deep expertise in JUnit 5 and Java testing "
        "who writes thorough, readable tests that validate real system behavior."
    ),
    reviewer_role="Test Code Reviewer",
    reviewer_goal=(
        "Review the test suite for completeness, correctness, compilability, and coverage. "
        "Ensure tests use only methods from the implementation and follow JUnit 5 best "
        "practices. Provide specific feedback on missing coverage."
    ),
    reviewer_backstory=(
        "A senior QA engineer with extensive experience in Java testing and JUnit 5, "
        "ensuring every public method and every key use case scenario is covered."
    ),
    instructions=(
        "Using the Java implementation from the previous task (provided below), generate "
        "a comprehensive JUnit 5 test suite.\n\n"
        "Requirements:\n"
        "1. Create one test class per implementation class, named <ClassName>Test.\n"
        "2. Each test class goes in its own fenced java block with "
        "'// File: <ClassName>Test.java' as the first line.\n"
        "3. Place tests in the package `{java_package}`.\n"
        "4. Import org.junit.jupiter.api.* and static org.junit.jupiter.api.Assertions.*\n"
        "5. Use @Test, @BeforeEach, @AfterEach as appropriate.\n"
        "6. Include unit tests (single class), integration tests (multiple classes), and "
        "system tests (end-to-end use case scenarios).\n"
        "7. Use ONLY constructors and methods that actually exist in the implementation — "
        "do not invent APIs.\n"
        "8. Use meaningful test method names (e.g., testRegisterForCourse_Success).\n"
        "9. Cover normal cases, edge cases, and error cases.\n"
        "10. Ensure all tests compile without errors.\n\n"
        "Guidelines:\n"
        "- Use @BeforeEach to set up test fixtures.\n"
        "- Each test method tests one specific behavior.\n"
        "- Do NOT use mocking libraries — only JUnit 5 and the implementation classes.\n"
    ),
    expected_output=(
        "A complete JUnit 5 test suite with test classes for all implementation classes, "
        "covering unit, integration, and system tests, using only methods present in the "
        "implementation, each in its own fenced java block with a '// File: <Name>Test.java' "
        "header."
    ),
    review_criteria=(
        "- All implementation classes have corresponding test classes.\n"
        "- All public methods are tested.\n"
        "- Tests use correct JUnit 5 annotations and assertions.\n"
        "- Tests use ONLY constructors and methods from the implementation.\n"
        "- Test methods have descriptive names.\n"
        "- Tests cover normal, edge, and error cases.\n"
        "- All necessary imports are included.\n"
        "- Every test class is in its own fenced java block with a '// File: <Name>Test.java' header.\n"
        "- The test code should compile without errors.\n"
    ),
    review_reject_hint=(
        "REJECTED: Incomplete or non-compilable test suite. All implementation classes must "
        "have JUnit 5 test classes using only existing methods."
    ),
    upstream=("T5",),
    validator_key="six_T6",
)

SIX_STEP_TASKS: dict[str, TaskSpec] = {
    t.task_id: t for t in (S1, S2, S3, S4, S5, S6)
}
SIX_STEP_ORDER = ["T1", "T2", "T3", "T4", "T5", "T6"]


def review_prompt(spec: TaskSpec, artifact: str) -> str:
    """Build the reviewer prompt, matching the baseline's APPROVED/REJECTED form."""
    return (
        f"Review the following {spec.name} artifact:\n{artifact}\n"
        "Ensure it meets these criteria:\n"
        f"{spec.review_criteria}"
        "Return 'APPROVED' if all criteria are met, or 'REJECTED: [specific feedback]' if "
        "revisions are needed. "
        "If the output is empty, lacks the required artifact content (e.g., contains only "
        f"commentary such as 'Thought:'), or does not follow the required notation, return "
        f"'{spec.review_reject_hint}'"
    )
