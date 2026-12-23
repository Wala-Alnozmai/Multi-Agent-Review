**Functional Requirements:**

FR1: Students can browse the course catalog for the upcoming term.
FR2: Students can view course details (instructor, schedule, capacity, prerequisites).
FR3: Students can register for courses online.
FR4: The system enforces prerequisites automatically.
FR5: Enrollment caps are enforced in real-time.
FR6: Students can drop a course within the published drop deadline without penalty.
FR7: Students can drop a course after the deadline with advisor approval.
FR8: Advisors can view their advisees' transcripts, planned schedules, and registration holds.
FR9: Advisors can approve or deny override requests.
FR10: The system notifies students of advisor decisions by email.
FR11: The registrar's office can manage the master course catalog.
FR12: The registrar's office can add, update, and deactivate courses.
FR13: The registrar's office can set enrollment caps.
FR14: The registrar's office can publish term calendars.
FR15: The registrar's office can place registration holds on student accounts.
FR16: Faculty and registrar staff must authenticate with university credentials.
FR17: Students authenticate through the university single sign-on service.
FR18: The system logs all override decisions and hold changes for audit purposes.
FR19: The system archives enrollment records at the end of each term.
FR20: The system generates utilization reports (seat fill rate per course, waitlist length distribution) for department planning.

**Non-Functional Requirements:**

NFR1: The system must ensure data integrity and consistency.
NFR2: The system must provide real-time feedback on course availability and registration status.
NFR3: The system must ensure the security and confidentiality of student and advisor data.
NFR4: The system must be accessible 24/7, with minimal downtime for maintenance.
NFR5: The system must provide clear and concise notifications to students and advisors.
NFR6: The system must be scalable to accommodate growing student populations.
NFR7: The system must be compatible with existing university systems and infrastructure.

**Actors:**

* Student: A university student who uses the system to browse the course catalog, view course details, register for courses, and manage their academic schedule.
* Advisor: A faculty advisor assigned to a student, who uses the system to view their advisee's transcripts, planned schedules, and registration holds, and to approve or deny override requests.
* Registrar: The registrar's office staff who manage the master course catalog, set enrollment caps, and publish term calendars.

**Use Cases:**

* UC1: Browse Course Catalog
	+ Description: Students can browse the course catalog for the upcoming term.
* UC2: View Course Details
	+ Description: Students can view course details (instructor, schedule, capacity, prerequisites).
* UC3: Register for Course
	+ Description: Students can register for courses online.
* UC4: Enforce Prerequisites
	+ Description: The system enforces prerequisites automatically.
* UC5: Manage Enrollment Caps
	+ Description: Enrollment caps are enforced in real-time.
* UC6: Drop Course
	+ Description: Students can drop a course within the published drop deadline without penalty.
* UC7: Advisor Approval
	+ Description: Students can drop a course after the deadline with advisor approval.
* UC8: View Adviser Information
	+ Description: Advisors can view their advisees' transcripts, planned schedules, and registration holds.
* UC9: Approve/Deny Override Requests
	+ Description: Advisors can approve or deny override requests.
* UC10: Notify Students of Advisor Decisions
	+ Description: The system notifies students of advisor decisions by email.
* UC11: Manage Course Catalog
	+ Description: The registrar's office can manage the master course catalog.
* UC12: Add/Update/Deactivate Courses
	+ Description: The registrar's office can add, update, and deactivate courses.
* UC13: Set Enrollment Caps
	+ Description: The registrar's office can set enrollment caps.
* UC14: Publish Term Calendars
	+ Description: The registrar's office can publish term calendars.
* UC15: Place Registration Holds
	+ Description: The registrar's office can place registration holds on student accounts.
* UC16: Authenticate with University Credentials
	+ Description: Faculty and registrar staff must authenticate with university credentials.
* UC17: Generate Utilization Reports
	+ Description: The system generates utilization reports (seat fill rate per course, waitlist length distribution) for department planning.

**UML Use Case Diagram:**

```plantuml
@startuml
left to right direction
actor Student
actor Advisor
actor Registrar
rectangle System {
  (Browse Course Catalog) [UC1]
  (View Course Details) [UC2]
  (Register for Course) [UC3]
  (Enforce Prerequisites) [UC4]
  (Manage Enrollment Caps) [UC5]
  (Drop Course) [UC6]
  (Advisor Approval) [UC7]
  (View Adviser Information) [UC8]
  (Approve/Deny Override Requests) [UC9]
  (Notify Students of Advisor Decisions) [UC10]
  (Manage Course Catalog) [UC11]
  (Add/Update/Deactivate Courses) [UC12]
  (Set Enrollment Caps) [UC13]
  (Publish Term Calendars) [UC14]
  (Place Registration Holds) [UC15]
  (Authenticate with University Credentials) [UC16]
  (Generate Utilization Reports) [UC17]
}

Student --> (Browse Course Catalog)
Student --> (View Course Details)
Student --> (Register for Course)
Student --> (Drop Course)

Advisor --> (View Adviser Information)
Advisor --> (Approve/Deny Override Requests)

Registrar --> (Manage Course Catalog)
Registrar --> (Add/Update/Deactivate Courses)
Registrar --> (Set Enrollment Caps)
Registrar --> (Publish Term Calendars)
Registrar --> (Place Registration Holds)

@enduml
```