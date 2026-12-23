**Requirements Analysis**

**Functional Requirements (FR):**

FR1: Students can browse the course catalog for the upcoming term.
FR2: Students can view detailed information about courses, including instructor, schedule, capacity, and prerequisites.
FR3: The system enforces prerequisites automatically, preventing students from registering for courses without completing prerequisite courses with a passing grade.
FR4: Students can register for courses online, with real-time enforcement of enrollment caps.
FR5: Students can join a waitlist if a course reaches capacity and are promoted automatically if a seat opens.
FR6: Students can drop a course within the published deadline without penalty.
FR7: Students require advisor approval for course drops after the deadline, submitted through the system.
FR8: Faculty advisors can view their advisees' transcripts, planned schedules, and registration holds.
FR9: Faculty advisors can approve or deny override requests, such as prerequisite waivers, over-capacity enrollment, and late drops.
FR10: The system notifies students of advisor decisions via email.
FR11: The registrar's office can manage the master course catalog, including adding, updating, and deactivating courses, setting enrollment caps, and publishing term calendars.
FR12: The registrar can place registration holds on student accounts, blocking registration until resolved.
FR13: System logs all override decisions and hold changes for audit purposes.
FR14: At the end of each term, the system archives enrollment records and generates utilization reports for department planning.

**Non-Functional Requirements (NFR):**

NFR1: The system must authenticate faculty and registrar staff with university credentials.
NFR2: Students must authenticate through the university's single sign-on service.
NFR3: The system must ensure data security and confidentiality.
NFR4: The system must provide a user-friendly interface for all actors.
NFR5: The system must be scalable to accommodate a growing number of users and courses.
NFR6: The system must ensure high availability and minimal downtime.
NFR7: The system must provide timely notifications to students regarding advisor decisions and hold changes.
NFR8: The system must maintain accurate and up-to-date records for auditing purposes.

**Actors:**

- Actor1: Student
- Actor2: Faculty Advisor
- Actor3: Registrar

**Use Cases:**

UC1: Browse Course Catalog (Student)
UC2: View Course Details (Student)
UC3: Register for Course (Student)
UC4: Join Waitlist (Student)
UC5: Drop Course (Student)
UC6: Request Advisor Approval (Student)
UC7: View Advisee Information (Faculty Advisor)
UC8: Approve/Deny Override Requests (Faculty Advisor)
UC9: Manage Course Catalog (Registrar)
UC10: Place Registration Hold (Registrar)
UC11: Approve/Deny Override Requests (Registrar)
UC12: Receive Notifications (Student)
UC13: Archive Enrollment Records (System)
UC14: Generate Utilization Reports (System)

**UML Use Case Diagram (PlantUML):**

```plantuml
@startuml
left to right direction

actor Student as S
actor FacultyAdvisor as FA
actor Registrar as R

rectangle System as Sys

S --> Sys : Browse Course Catalog (UC1)
S --> Sys : View Course Details (UC2)
S --> Sys : Register for Course (UC3)
S --> Sys : Join Waitlist (UC4)
S --> Sys : Drop Course (UC5)
S --> Sys : Request Advisor Approval (UC6)
FA --> Sys : View Advisee Information (UC7)
FA --> Sys : Approve/Deny Override Requests (UC8)
R --> Sys : Manage Course Catalog (UC9)
R --> Sys : Place Registration Hold (UC10)
R --> Sys : Approve/Deny Override Requests (UC11)
Sys --> S : Receive Notifications (UC12)
Sys --> Sys : Archive Enrollment Records (UC13)
Sys --> Sys : Generate Utilization Reports (UC14)

@enduml
```