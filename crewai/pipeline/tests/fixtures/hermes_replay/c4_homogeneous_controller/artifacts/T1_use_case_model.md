**Functional Requirements:**

FR1: Students can browse the course catalog for the upcoming term.
FR2: Students can view course details (instructor, schedule, capacity, prerequisites).
FR3: Students can register for courses online.
FR4: The system enforces prerequisites automatically.
FR5: Enrollment caps are enforced in real-time.
FR6: Students can drop a course within the published drop deadline without penalty.
FR7: Students can submit override requests (e.g., prerequisite waivers, over-capacity enrollment, late drops) for advisor approval.
FR8: Advisors can view their advisees' transcripts, planned schedules, and registration holds.
FR9: Advisors can approve or deny override requests.
FR10: The system notifies students of advisor decisions by email.
FR11: The registrar's office can manage the master course catalog (adding, updating, and deactivating courses).
FR12: The registrar's office can set enrollment caps and publish term calendars.
FR13: The registrar's office can place registration holds on student accounts.
FR14: Faculty and registrar staff must authenticate with university credentials.
FR15: Students authenticate through the university single sign-on service.
FR16: The system logs all override decisions and hold changes for audit purposes.
FR17: The system archives enrollment records at the end of each term.
FR18: The system generates utilization reports (seat fill rate per course, waitlist length distribution) for department planning.

**Non-Functional Requirements:**

NFR1: The system must ensure data integrity and consistency.
NFR2: The system must provide real-time feedback on course availability and registration status.
NFR3: The system must ensure secure authentication and authorization for all users.
NFR4: The system must provide audit trails for all system activities.
NFR5: The system must be scalable to handle increasing student enrollment.
NFR6: The system must be user-friendly and intuitive for students and advisors.

**Actors:**

* Student: A university student who uses the system to browse the course catalog, view course details, register for courses, and submit override requests.
* Advisor: A faculty advisor assigned to a student, who can view their advisees' transcripts, planned schedules, and registration holds, and approve or deny override requests.
* Registrar: The registrar's office staff who manage the master course catalog, set enrollment caps, and publish term calendars.

**Use Cases:**

* UC1: Browse Course Catalog (Student can browse the course catalog for the upcoming term.)
* UC2: View Course Details (Student can view course details (instructor, schedule, capacity, prerequisites).)
* UC3: Register for Course (Student can register for courses online.)
* UC4: Enforce Prerequisites (The system enforces prerequisites automatically.)
* UC5: Drop Course (Student can drop a course within the published drop deadline without penalty.)
* UC6: Submit Override Request (Student can submit override requests (e.g., prerequisite waivers, over-capacity enrollment, late drops) for advisor approval.)
* UC7: View Advisee Information (Advisor can view their advisees' transcripts, planned schedules, and registration holds.)
* UC8: Approve/Deny Override Request (Advisor can approve or deny override requests.)
* UC9: Manage Course Catalog (Registrar can manage the master course catalog (adding, updating, and deactivating courses).)
* UC10: Set Enrollment Cap (Registrar can set enrollment caps and publish term calendars.)
* UC11: Place Registration Hold (Registrar can place registration holds on student accounts.)
* UC12: Authenticate (Faculty and registrar staff must authenticate with university credentials; students authenticate through the university single sign-on service.)
* UC13: Log Override Decisions (The system logs all override decisions and hold changes for audit purposes.)
* UC14: Archive Enrollment Records (The system archives enrollment records at the end of each term.)
* UC15: Generate Utilization Reports (The system generates utilization reports (seat fill rate per course, waitlist length distribution) for department planning.)

**UML Use Case Diagram (PlantUML):**

```plantuml
@startuml
left to right direction
actor Student
actor Advisor
actor Registrar
rectangle System {
  (Register for Course)
  (Enforce Prerequisites)
  (Drop Course)
  (Submit Override Request)
  (View Advisee Information)
  (Approve/Deny Override Request)
  (Manage Course Catalog)
  (Set Enrollment Cap)
  (Place Registration Hold)
  (Authenticate)
  (Log Override Decisions)
  (Archive Enrollment Records)
  (Generate Utilization Reports)
}

Student --> (Register for Course)
Student --> (Drop Course)
Student --> (Submit Override Request)
Advisor --> (View Advisee Information)
Advisor --> (Approve/Deny Override Request)
Registrar --> (Manage Course Catalog)
Registrar --> (Set Enrollment Cap)
Registrar --> (Place Registration Hold)
@enduml
```