**Requirements Analysis**

**Functional Requirements (FR):**

FR1: Browse Course Catalog - Students can view the course offerings for the upcoming term.
FR2: View Course Details - Students can access detailed information about a course, including instructor, schedule, capacity, and prerequisites.
FR3: Register for Courses - Students can enroll in courses online, provided they meet prerequisites and the course is not at capacity.
FR4: Drop Courses - Students can drop courses within the specified deadline without penalty; after the deadline, advisor approval is required.
FR5: Waitlist Management - Students can join waitlists for full courses and are automatically enrolled if a seat becomes available.
FR6: Advisor Approval - Faculty advisors can approve or deny override requests, such as prerequisite waivers or over-capacity enrollment.
FR7: Hold Management - The registrar's office can place and remove registration holds on student accounts.
FR8: Override Decision Notification - The system sends email notifications to students about advisor decisions on override requests.
FR9: Course Catalog Management - The registrar's office can add, update, and deactivate courses, set enrollment caps, and publish term calendars.
FR10: Audit Logging - The system logs all override decisions and hold changes for audit purposes.
FR11: Utilization Reporting - The system generates reports on course enrollment and waitlist statistics at the end of each term.

**Non-Functional Requirements (NFR):**

NFR1: Real-time Enforcement - The system enforces real-time prerequisite checks and enrollment caps.
NFR2: Security - Faculty and registrar staff authenticate using university credentials, while students use the university's single sign-on service.
NFR3: User Interface - The system provides an intuitive, user-friendly interface for all actors.
NFR4: Performance - The system ensures quick response times for all interactions.
NFR5: Data Integrity - The system maintains data integrity and consistency across all operations.
NFR6: Auditability - All critical actions are logged for auditing purposes.
NFR7: Scalability - The system can handle a growing number of students, faculty, and courses without significant performance degradation.

**Use Case Modeling**

**Actors:**

- Student
- Faculty Advisor
- Registrar

**Use Cases:**

UC1: Browse Course Catalog (Student) - Students can view the list of courses available for the upcoming term.
UC2: View Course Details (Student) - Students can access detailed information about a course.
UC3: Register for Courses (Student) - Students can enroll in courses, provided they meet prerequisites and the course is not at capacity.
UC4: Drop Courses (Student) - Students can drop courses within the published deadline without penalty; after the deadline, advisor approval is required.
UC5: Join Waitlist (Student) - Students can join waitlists for full courses and are automatically enrolled if a seat becomes available.
UC6: Approve Overrides (Faculty Advisor) - Faculty advisors can approve or deny override requests, such as prerequisite waivers or over-capacity enrollment.
UC7: Manage Holds (Registrar) - The registrar's office can place and remove registration holds on student accounts.
UC8: Notify Students of Decisions (System) - The system sends email notifications to students about advisor decisions on override requests.
UC9: Manage Course Catalog (Registrar) - The registrar's office can add, update, and deactivate courses, set enrollment caps, and publish term calendars.
UC10: Audit Logging (System) - The system logs all override decisions and hold changes for audit purposes.
UC11: Generate Utilization Reports (System) - The system generates reports on course enrollment and waitlist statistics at the end of each term.

**UML Use Case Diagram (PlantUML):**

```plantuml
@startuml
!define PLANTUML_COLOR_WHITE  #FFFFFF
!define PLANTUML_COLOR_GRAY #CCCCCC
!define PLANTUML_COLOR_LIGHT_GRAY #F2F2F2
!define PLANTUML_COLOR_BLACK #000000
!define PLANTUML_COLOR_RED #FF0000
!define PLANTUML_COLOR_GREEN #008000
!define PLANTUML_COLOR_BLUE #0000FF

skinparam background #F9F9F9
skinparam handNotation Natural

actor Student
actor FacultyAdvisor
actor Registrar

rectangle System as Sys {
    <<include UC1: Browse Course Catalog>>
    <<include UC2: View Course Details>>
    <<include UC3: Register for Courses>>
    <<include UC4: Drop Courses>>
    <<include UC5: Join Waitlist>>
    <<include UC6: Approve Overrides>>
    <<include UC7: Manage Holds>>
    <<include UC8: Notify Students of Decisions>>
    <<include UC9: Manage Course Catalog>>
    <<include UC10: Audit Logging>>
    <<include UC11: Generate Utilization Reports>>
}

Student --> Sys : UC1
Student --> Sys : UC2
Student --> Sys : UC3
Student --> Sys : UC4
Student --> Sys : UC5
FacultyAdvisor --> Sys : UC6
Registrar --> Sys : UC7
Sys --> Student : UC8
Sys --> Registrar : UC9
Sys : UC10
Sys : UC11

@enduml
```

This document provides a comprehensive requirements analysis and use case modeling for the University Course Registration and Advising System (UCRAS). It includes functional and non-functional requirements, identified actors, use cases with unique IDs, and a UML use-case diagram in PlantUML notation.