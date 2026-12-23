"""Six-task UML-to-Java lifecycle: agent personas, producer prompts, review rubrics.

This pipeline implements:
- T1: Use Case Modeling (Requirements Analysis)
- T2: Use Case Specification (Requirements Analysis)
- T3: Domain Modeling (Analysis)
- T4: Design Modeling (Design)
- T5: Java Implementation (Implementation)
- T6: JUnit 5 Testing (Testing)

Each task has a producer agent, reviewer agent, and optional controller mediation.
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
    name="Use Case Modeling",
    artifact_filename="T1_use_case_model.md",
    producer_role="Use Case Modeling Expert",
    producer_goal=(
        "Extract atomic functional and non-functional requirements, assign unique "
        "FR/NFR identifiers, maintain traceability to the system description, "
        "identify actors and use cases, and represent their associations, include, "
        "and extend relationships in a UML use-case diagram."
    ),
    producer_backstory=(
        "An accomplished use case modeling expert known for creating comprehensive "
        "use case models that accurately capture system requirements, actors, and "
        "their interactions through clear UML diagrams."
    ),
    reviewer_role="Use Case Model Reviewer",
    reviewer_goal=(
        "Review the use case model for completeness, clarity, correct UML notation, "
        "and traceability to requirements. Provide specific, actionable feedback if "
        "any improvement is needed."
    ),
    reviewer_backstory=(
        "A senior UML analyst with deep expertise in requirements analysis and use "
        "case modeling, renowned for ensuring complete and accurate system boundary "
        "definitions."
    ),
    instructions=(
        "### System Description\\n"
        "{system_description}\\n\\n"
        "### Task\\n"
        "1. Extract and identify all atomic functional requirements (FR) and non-functional "
        "requirements (NFR) from the system description. Assign unique identifiers (FR1, FR2, ..., "
        "NFR1, NFR2, ...) and maintain traceability to the system description.\\n"
        "2. Identify all actors (external entities interacting with the system).\\n"
        "3. Identify all use cases (system functionalities from actor perspectives).\\n"
        "4. Represent the system boundary, actors, use cases, and their relationships (associations, "
        "<<include>>, <<extend>>) in a UML use-case diagram using PlantUML notation.\\n"
        "\\nGuidelines:\\n"
        "- Functional requirements describe specific system actions (e.g., 'User can register for courses').\\n"
        "- Non-functional requirements describe system qualities (e.g., 'System must ensure data security').\\n"
        "- Actors are external entities (e.g., Student, Administrator, System Clock).\\n"
        "- Use cases are system functions (e.g., 'Register for Course', 'Generate Report').\\n"
        "- Use <<include>> for mandatory sub-functionality, <<extend>> for optional extensions.\\n"
        "- Output format:\\n"
        "  **Functional Requirements:**\\n"
        "    FR1: Description\\n"
        "    FR2: Description\\n"
        "  **Non-Functional Requirements:**\\n"
        "    NFR1: Description\\n"
        "  **Actors:**\\n"
        "    - Actor1: Description\\n"
        "  **Use Cases:**\\n"
        "    - UC1: Name (Description)\\n"
        "  **UML Use Case Diagram (PlantUML):**\\n"
        "    ```plantuml\\n"
        "    @startuml\\n"
        "    left to right direction\\n"
        "    actor Student\\n"
        "    rectangle System {\\n"
        "      usecase UC1 as \\\"Register for Course\\\"\\n"
        "      Student --> UC1\\n"
        "    }\\n"
        "    @enduml\\n"
        "    ```\\n"
    ),
    expected_output=(
        "A structured document containing:\\n"
        "1. All functional requirements with unique FR identifiers\\n"
        "2. All non-functional requirements with unique NFR identifiers\\n"
        "3. List of actors and their descriptions\\n"
        "4. List of use cases and their descriptions\\n"
        "5. Complete UML use-case diagram in PlantUML notation showing system boundary, "
        "actors, use cases, and relationships"
    ),
    review_criteria=(
        "- All functional and non-functional requirements are extracted and uniquely identified.\\n"
        "- All actors are identified with clear descriptions.\\n"
        "- All use cases are identified and traceable to requirements.\\n"
        "- The UML diagram uses correct PlantUML syntax.\\n"
        "- System boundary is clearly defined.\\n"
        "- Associations, <<include>>, and <<extend>> relationships are used correctly.\\n"
        "- No requirements, actors, or use cases are missing or ambiguous.\\n"
    ),
    review_reject_hint=(
        "REJECTED: Incomplete use case model. Must include FR/NFR lists, actors, use cases, "
        "and a valid PlantUML use-case diagram."
    ),
    upstream=(),
    validator_key="T1",
)

T2 = TaskSpec(
    task_id="T2",
    name="Use Case Specification",
    artifact_filename="T2_use_case_specifications.md",
    producer_role="Use Case Specification Expert",
    producer_goal=(
        "Write detailed specifications for every use case, including actors, "
        "preconditions, postconditions, main flows, and alternative flows. Derive "
        "user-initiated system operations and define their parameters and return types."
    ),
    producer_backstory=(
        "A meticulous requirements analyst known for producing complete, precise use "
        "case specifications that serve as the foundation for domain and design modeling."
    ),
    reviewer_role="Use Case Specification Reviewer",
    reviewer_goal=(
        "Evaluate use case specifications for completeness, consistency with the use "
        "case model, and correct identification of system operations. Provide detailed "
        "revision feedback if necessary."
    ),
    reviewer_backstory=(
        "A senior systems analyst with extensive experience in validating use case "
        "specifications for clarity, completeness, and traceability."
    ),
    instructions=(
        "### Use Case Model\\n"
        "{T1_use_case_model}\\n\\n"
        "### Task\\n"
        "For every use case identified in the use case model above, write a detailed "
        "specification that includes:\\n"
        "1. **Use Case Name** (from the model)\\n"
        "2. **Actors** involved\\n"
        "3. **Preconditions** (system state before execution)\\n"
        "4. **Postconditions** (system state after successful execution)\\n"
        "5. **Main Flow** (step-by-step normal scenario)\\n"
        "6. **Alternative Flows** (exceptional or variant scenarios)\\n"
        "7. **System Operations** derived from the flows (format: `operationName(param1: Type, ...): ReturnType`)\\n"
        "\\nGuidelines:\\n"
        "- Every use case must have a complete specification.\\n"
        "- Main flow should be numbered steps (1, 2, 3, ...).\\n"
        "- Alternative flows should reference the main flow step they branch from (e.g., '3a: If..., ').\\n"
        "- System operations are user-initiated actions extracted from the flows (e.g., 'registerStudent(studentID: String, courseID: String): Boolean').\\n"
        "- Use clear, consistent terminology.\\n"
        "\\nOutput format:\\n"
        "  **UC1: Register for Course**\\n"
        "  - Actors: Student\\n"
        "  - Preconditions: Student is logged in and authenticated\\n"
        "  - Postconditions: Student is registered for the course\\n"
        "  - Main Flow:\\n"
        "    1. Student selects a course\\n"
        "    2. System validates prerequisites\\n"
        "    3. System registers student\\n"
        "    4. System confirms registration\\n"
        "  - Alternative Flows:\\n"
        "    2a: If prerequisites not met, system displays error\\n"
        "  - System Operations:\\n"
        "    - selectCourse(studentID: String, courseID: String): Course\\n"
        "    - registerForCourse(studentID: String, courseID: String): Boolean\\n"
    ),
    expected_output=(
        "A complete set of use case specifications, one for each use case in the model, "
        "with actors, preconditions, postconditions, main flows, alternative flows, and "
        "all derived system operations with typed parameters and return types."
    ),
    review_criteria=(
        "- Every use case from T1 has a detailed specification.\\n"
        "- Each specification includes actors, preconditions, postconditions, main flow, and alternative flows.\\n"
        "- Main flows are numbered; alternative flows reference the branching step.\\n"
        "- System operations are clearly identified with parameters and return types.\\n"
        "- No ambiguity or inconsistency with the use case model.\\n"
        "- Terminology is consistent across all specifications.\\n"
    ),
    review_reject_hint=(
        "REJECTED: Incomplete or missing use case specifications. Every use case must "
        "have actors, preconditions, postconditions, flows, and system operations."
    ),
    upstream=("T1",),
    validator_key="T2",
)

T3 = TaskSpec(
    task_id="T3",
    name="Domain Modeling",
    artifact_filename="T3_domain_model.md",
    producer_role="Domain Modeling Expert",
    producer_goal=(
        "Identify domain classes, attributes, associations, and multiplicities without "
        "introducing implementation-level details. Create a conceptual UML class diagram."
    ),
    producer_backstory=(
        "An expert in object-oriented analysis, skilled at extracting conceptual domain "
        "models from use case specifications and representing them as clear UML class diagrams."
    ),
    reviewer_role="Domain Model Reviewer",
    reviewer_goal=(
        "Review the domain model for completeness, correct UML notation, appropriate "
        "abstraction level (no implementation details), and consistency with use case "
        "specifications."
    ),
    reviewer_backstory=(
        "A senior OO analyst with deep knowledge of domain-driven design and UML, "
        "ensuring domain models remain conceptual and implementation-independent."
    ),
    instructions=(
        "### Use Case Specifications\\n"
        "{T2_use_case_specifications}\\n\\n"
        "### Task\\n"
        "Based on the use case specifications above, create a UML class diagram representing "
        "the domain model. This is a *conceptual* model — focus on domain concepts, not "
        "implementation.\\n"
        "\\nSteps:\\n"
        "1. Identify domain classes (nouns from use cases: Student, Course, Registration, etc.)\\n"
        "2. Identify attributes for each class (simple types only: String, int, Date, etc.)\\n"
        "3. Identify associations between classes (e.g., Student enrolls in Course)\\n"
        "4. Specify multiplicities for each association (1, 0..1, 1..*, 0..*, etc.)\\n"
        "5. Represent the domain model as a UML class diagram in PlantUML notation.\\n"
        "\\nGuidelines:\\n"
        "- Do NOT include methods, constructors, visibility modifiers, or getters/setters.\\n"
        "- Do NOT introduce implementation classes like lists, maps, or database tables.\\n"
        "- Use association names and role names where helpful.\\n"
        "- Use composition/aggregation only when semantically justified.\\n"
        "\\nOutput format:\\n"
        "  **Domain Classes:**\\n"
        "  - Student: studentID, name, email\\n"
        "  - Course: courseID, courseName, credits\\n"
        "  **Associations:**\\n"
        "  - Student enrolls in Course (0..* to 0..*)\\n"
        "  **UML Domain Model (PlantUML):**\\n"
        "    ```plantuml\\n"
        "    @startuml\\n"
        "    class Student {\\n"
        "      studentID: String\\n"
        "      name: String\\n"
        "    }\\n"
        "    class Course {\\n"
        "      courseID: String\\n"
        "      courseName: String\\n"
        "    }\\n"
        "    Student \\\"0..*\\\" -- \\\"0..*\\\" Course : enrolls in\\n"
        "    @enduml\\n"
        "    ```\\n"
    ),
    expected_output=(
        "A conceptual domain model containing:\\n"
        "1. List of domain classes with attributes\\n"
        "2. List of associations with multiplicities\\n"
        "3. Complete UML class diagram in PlantUML notation without methods or implementation details"
    ),
    review_criteria=(
        "- All domain classes are identified from the use case specifications.\\n"
        "- Attributes are simple types (no collections or implementation types).\\n"
        "- Associations and multiplicities are correct and semantically meaningful.\\n"
        "- No methods, constructors, or visibility modifiers (conceptual model only).\\n"
        "- PlantUML syntax is correct.\\n"
        "- The model is traceable to the use case specifications.\\n"
    ),
    review_reject_hint=(
        "REJECTED: Invalid or incomplete domain model. Must be a conceptual UML class "
        "diagram with classes, attributes, and associations — no implementation details."
    ),
    upstream=("T2",),
    validator_key="T3",
)

T4 = TaskSpec(
    task_id="T4",
    name="Design Modeling",
    artifact_filename="T4_design_model.md",
    producer_role="Design Modeling Expert",
    producer_goal=(
        "Model object lifelines, method calls, message order, and return flows for each "
        "system operation. Transform the analysis artifacts into implementation-oriented "
        "classes with typed attributes, operations, visibility, relationships, and navigability."
    ),
    producer_backstory=(
        "A skilled software designer expert in creating detailed UML sequence diagrams and "
        "design class diagrams that bridge conceptual models and executable code."
    ),
    reviewer_role="Design Model Reviewer",
    reviewer_goal=(
        "Review design models for completeness, correct UML notation, traceability to domain "
        "model and system operations, and readiness for implementation. Provide specific feedback."
    ),
    reviewer_backstory=(
        "A senior software architect experienced in validating design models for correctness, "
        "completeness, and implementability in object-oriented systems."
    ),
    instructions=(
        "### Domain Model\\n"
        "{T3_domain_model}\\n\\n"
        "### Task\\n"
        "Transform the conceptual domain model into an implementation-ready design model:\\n"
        "\\n**Part 1: UML Sequence Diagrams**\\n"
        "For each system operation identified in T2, create a UML sequence diagram showing:\\n"
        "- Object lifelines (instances of domain classes)\\n"
        "- Method calls (messages) in order\\n"
        "- Return flows\\n"
        "- Control logic (loops, conditionals) using UML fragments (opt, alt, loop)\\n"
        "\\n**Part 2: Design Class Diagram**\\n"
        "Refine the domain model into a design class diagram by adding:\\n"
        "- Visibility modifiers (private, public, protected)\\n"
        "- Method signatures derived from sequence diagrams\\n"
        "- Typed attributes and return types\\n"
        "- Navigability arrows on associations\\n"
        "- Collection types where needed (List<T>, Set<T>, Map<K,V>)\\n"
        "\\nGuidelines:\\n"
        "- Each system operation should have a sequence diagram.\\n"
        "- Sequence diagrams must be in PlantUML notation.\\n"
        "- Design classes must include constructors, getters, setters, and business methods.\\n"
        "- Use Java/UML type notation (String, int, boolean, List<Course>, etc.).\\n"
        "\\nOutput format:\\n"
        "  **Sequence Diagrams (PlantUML):**\\n"
        "  ```plantuml\\n"
        "  @startuml\\n"
        "  actor Student\\n"
        "  Student -> System: registerForCourse(studentID, courseID)\\n"
        "  System -> Course: checkPrerequisites(studentID)\\n"
        "  Course --> System: prerequisitesMet\\n"
        "  System --> Student: registrationConfirmed\\n"
        "  @enduml\\n"
        "  ```\\n"
        "  **Design Class Diagram (PlantUML):**\\n"
        "  ```plantuml\\n"
        "  @startuml\\n"
        "  class Student {\\n"
        "    - studentID: String\\n"
        "    - name: String\\n"
        "    + Student(studentID: String, name: String)\\n"
        "    + registerForCourse(courseID: String): boolean\\n"
        "  }\\n"
        "  @enduml\\n"
        "  ```\\n"
    ),
    expected_output=(
        "A complete design model containing:\\n"
        "1. UML sequence diagrams (PlantUML) for all system operations\\n"
        "2. A refined design class diagram (PlantUML) with visibility, methods, typed attributes, "
        "navigability, and implementation-ready detail"
    ),
    review_criteria=(
        "- Every system operation from T2 has a sequence diagram.\\n"
        "- Sequence diagrams show correct message flow, object lifelines, and return values.\\n"
        "- Design class diagram includes all classes from T3 plus implementation details.\\n"
        "- All attributes have visibility and types.\\n"
        "- All methods have visibility, parameters, and return types.\\n"
        "- PlantUML syntax is correct for both diagram types.\\n"
        "- The design is traceable to the domain model and system operations.\\n"
    ),
    review_reject_hint=(
        "REJECTED: Incomplete or invalid design model. Must include sequence diagrams for "
        "all system operations and a complete design class diagram with visibility and methods."
    ),
    upstream=("T3",),
    validator_key="T4",
)

T5 = TaskSpec(
    task_id="T5",
    name="Java Implementation",
    artifact_filename="T5_implementation.java",
    producer_role="Java Implementation Expert",
    producer_goal=(
        "Generate complete Java classes that implement the design, interactions, operation "
        "signatures, relationships, and method logic exactly as specified in the design model."
    ),
    producer_backstory=(
        "An experienced Java developer skilled in translating UML design models into clean, "
        "compilable, well-structured Java code that faithfully implements all design decisions."
    ),
    reviewer_role="Java Code Reviewer",
    reviewer_goal=(
        "Review the Java implementation for completeness, correctness, compilability, and "
        "fidelity to the design model. Ensure all classes, methods, and relationships are "
        "correctly implemented."
    ),
    reviewer_backstory=(
        "A senior Java developer and code reviewer with deep expertise in object-oriented "
        "implementation and design-to-code traceability."
    ),
    instructions=(
        "### Design Model\\n"
        "{T4_design_model}\\n\\n"
        "### Task\\n"
        "Implement all classes from the design class diagram as complete, compilable Java code.\\n"
        "\\nRequirements:\\n"
        "1. Create one .java file per class\\n"
        "2. Include all attributes with correct visibility and types\\n"
        "3. Include all constructors\\n"
        "4. Include all getters and setters\\n"
        "5. Implement all business methods with complete logic (not stubs)\\n"
        "6. Use correct Java syntax for collections (ArrayList<>, HashMap<>, etc.)\\n"
        "7. Include all necessary imports\\n"
        "8. Add associations as object references (e.g., List<Course> for 0..* relationships)\\n"
        "9. Ensure the code compiles without errors\\n"
        "\\nGuidelines:\\n"
        "- Follow the design model exactly.\\n"
        "- Use meaningful variable names.\\n"
        "- Add brief comments for complex logic.\\n"
        "- Do NOT use external libraries beyond java.util.\\n"
        "\\nOutput format:\\n"
        "  Provide each class in a separate fenced code block with a comment indicating the file name:\\n"
        "  ```java\\n"
        "  // File: Student.java\\n"
        "  import java.util.ArrayList;\\n"
        "  import java.util.List;\\n"
        "  \\n"
        "  public class Student {\\n"
        "      private String studentID;\\n"
        "      private String name;\\n"
        "      private List<Course> courses;\\n"
        "      \\n"
        "      public Student(String studentID, String name) {\\n"
        "          this.studentID = studentID;\\n"
        "          this.name = name;\\n"
        "          this.courses = new ArrayList<>();\\n"
        "      }\\n"
        "      \\n"
        "      public boolean registerForCourse(Course course) {\\n"
        "          // Implementation\\n"
        "          return courses.add(course);\\n"
        "      }\\n"
        "      // ... getters/setters\\n"
        "  }\\n"
        "  ```\\n"
    ),
    expected_output=(
        "Complete, compilable Java implementation of all classes from the design model, "
        "with all attributes, constructors, getters, setters, and business methods fully "
        "implemented (no stubs)."
    ),
    review_criteria=(
        "- All classes from the design model are implemented.\\n"
        "- All attributes have correct visibility, types, and initialization.\\n"
        "- All constructors are present and correct.\\n"
        "- All getters and setters are present.\\n"
        "- All business methods are fully implemented (not stubs).\\n"
        "- Associations are implemented as object references with correct collection types.\\n"
        "- All necessary imports are included.\\n"
        "- The code follows Java syntax and should compile without errors.\\n"
        "- The implementation is traceable to the design model.\\n"
    ),
    review_reject_hint=(
        "REJECTED: Incomplete or non-compilable Java code. All classes must be fully "
        "implemented with complete method bodies, not stubs."
    ),
    upstream=("T4",),
    validator_key="T5",
)

T6 = TaskSpec(
    task_id="T6",
    name="JUnit 5 Testing",
    artifact_filename="T6_tests.java",
    producer_role="JUnit Test Engineer",
    producer_goal=(
        "Generate compilable unit, integration, and system tests using only constructors "
        "and methods present in the implementation. Cover all public methods and critical "
        "scenarios from the use case specifications."
    ),
    producer_backstory=(
        "A skilled test automation engineer with expertise in JUnit 5, test-driven development, "
        "and ensuring comprehensive test coverage for Java applications."
    ),
    reviewer_role="Test Code Reviewer",
    reviewer_goal=(
        "Review the test suite for completeness, correctness, compilability, and coverage. "
        "Ensure tests use only methods from the implementation and follow JUnit 5 best practices."
    ),
    reviewer_backstory=(
        "A senior QA engineer and test architect with extensive experience in Java testing, "
        "JUnit 5, and test quality assurance."
    ),
    instructions=(
        "### Java Implementation\\n"
        "{T5_implementation}\\n\\n"
        "### Task\\n"
        "Generate a comprehensive JUnit 5 test suite for the implementation above.\\n"
        "\\nRequirements:\\n"
        "1. Create test classes for all implementation classes (e.g., StudentTest, CourseTest)\\n"
        "2. Use JUnit 5 annotations (@Test, @BeforeEach, @AfterEach, etc.)\\n"
        "3. Test all public methods\\n"
        "4. Include unit tests (single class), integration tests (multiple classes), and "
        "system tests (end-to-end scenarios from use cases)\\n"
        "5. Use assertions (assertEquals, assertTrue, assertFalse, assertNotNull, etc.)\\n"
        "6. Use ONLY constructors and methods that exist in the implementation\\n"
        "7. Ensure all tests compile without errors\\n"
        "8. Cover normal cases, edge cases, and error cases\\n"
        "\\nGuidelines:\\n"
        "- One test class per implementation class, named <ClassName>Test\\n"
        "- Use @BeforeEach to set up test fixtures\\n"
        "- Each test method should test one specific behavior\\n"
        "- Use descriptive test method names (e.g., testRegisterForCourse_Success)\\n"
        "- Do NOT mock or use external test libraries beyond JUnit 5\\n"
        "\\nOutput format:\\n"
        "  Provide each test class in a separate fenced code block:\\n"
        "  ```java\\n"
        "  // File: StudentTest.java\\n"
        "  import org.junit.jupiter.api.Test;\\n"
        "  import org.junit.jupiter.api.BeforeEach;\\n"
        "  import static org.junit.jupiter.api.Assertions.*;\\n"
        "  \\n"
        "  public class StudentTest {\\n"
        "      private Student student;\\n"
        "      \\n"
        "      @BeforeEach\\n"
        "      public void setUp() {\\n"
        "          student = new Student(\\\"S001\\\", \\\"John Doe\\\");\\n"
        "      }\\n"
        "      \\n"
        "      @Test\\n"
        "      public void testRegisterForCourse_Success() {\\n"
        "          Course course = new Course(\\\"CS101\\\", \\\"Intro to CS\\\", 3);\\n"
        "          assertTrue(student.registerForCourse(course));\\n"
        "      }\\n"
        "  }\\n"
        "  ```\\n"
    ),
    expected_output=(
        "A complete JUnit 5 test suite with test classes for all implementation classes, "
        "covering unit, integration, and system tests, using only methods present in the "
        "implementation, with compilable and runnable tests."
    ),
    review_criteria=(
        "- All implementation classes have corresponding test classes.\\n"
        "- All public methods are tested.\\n"
        "- Tests use correct JUnit 5 annotations and assertions.\\n"
        "- Tests use ONLY constructors and methods from the implementation.\\n"
        "- Test methods have descriptive names.\\n"
        "- Tests cover normal, edge, and error cases.\\n"
        "- All necessary imports are included.\\n"
        "- The test code should compile without errors.\\n"
        "- Tests are runnable and provide meaningful assertions.\\n"
    ),
    review_reject_hint=(
        "REJECTED: Incomplete or non-compilable test suite. All implementation classes must "
        "have test classes with comprehensive JUnit 5 tests using only existing methods."
    ),
    upstream=("T5",),
    validator_key="T6",
)


# Task registry — order matters for the pipeline
TASKS = [T1, T2, T3, T4, T5, T6]
TASK_MAP = {t.task_id: t for t in TASKS}
