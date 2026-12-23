**Part 1 — UML Sequence Diagrams**

1. Student Enrollment with Enrollments List
@startuml
Student->Course: registerForCourse(courseID: String)
Course-- Registration: hasEnrollment
Registration->Student: enrollsIn
Registration-- Course: hasEnrollment
Student->Student.enrollments: add(registration: Registration)
@enduml

2. Waitlist Addition with Waitlists List
@startuml
Student->Course: addToWaitlist(courseID: String)
Course-- Waitlist: hasWaitlist
Waitlist->Student: waitlistedFor
Waitlist-- Course: hasWaitlist
Student->Student.waitlists: add(waitlist: Waitlist)
@enduml

3. Override Request with OverrideRequest field
@startuml
Student->Course: submitOverrideRequest(courseID: String, advisorDecision: boolean)
Course-- Registration: hasOverrideRequest
Registration-- OverrideRequest: hasOverrideRequest
@enduml

4. Course Drop with Enrollments List
@startuml
Student->Registration: dropFromCourse(courseID: String)
Registration-- Course: hasEnrollment
Student->Student.enrollments: remove(registration: Registration)
@enduml

5. Waitlist Removal with Waitlists List
@startuml
Student->Waitlist: removeFromWaitlist(courseID: String)
Waitlist-- Course: hasWaitlist
Student->Student.waitlists: remove(waitlist: Waitlist)
@enduml

6. Term Calendar Update
@startuml
Term->TermCalendar: updateTermCalendar(courseID: String, startDate: Date, endDate: Date)
Term-- TermCalendar: hasCurrentTermCalendar
@enduml

7. Hold Application with Holds List
@startuml
Student->Hold: applyHold(holdType: String, reason: String)
Student-- Hold: hasHold
@enduml

8. Audit Logging
@startuml
System->AuditDetails: logAction(action: String, details: String)
AuditDetails-- System: isInAuditLog
@enduml

9. Report Generation
@startuml
System->Report: generateReport(reportType: String, data: List<ReportData>)
Report-- System: isGeneratedReport
@enduml

**Part 2 — Design Class Diagram**

@startuml
class Student {
  - studentId: String
  - name: String
  - email: String
  - enrollments: List<Registration>
  - waitlists: List<Waitlist>
  - holds: List<Hold>

  + Student(studentId: String, name: String, email: String)
  + addEnrollment(registration: Registration): void
  + removeEnrollment(registration: Registration): void
  + addWaitlist(waitlist: Waitlist): void
  + removeWaitlist(waitlist: Waitlist): void
  + applyHold(holdType: String, reason: String): void
  + registerForCourse(courseID: String): Registration
  + dropFromCourse(courseID: String): Registration?
  + getEnrollments(): List<Registration>
  + getWaitlists(): List<Waitlist>
  + getHolds(): List<Hold>
}

class Course {
  - courseId: String
  - courseName: String
  - instructor: String
  - schedule: String
  - capacity: int
  - prerequisites: List<String>
  - enrollments: List<Registration>
  - waitlists: List<Waitlist>
  - overrideRequests: List<OverrideRequest>
  - currentTermCalendar: TermCalendar

  + Course(courseId: String, courseName: String, instructor: String, schedule: String, capacity: int, prerequisites: List<String>)
  + addEnrollment(registration: Registration): void
  + removeEnrollment(registration: Registration): void
  + addWaitlist(waitlist: Waitlist): void
  + removeWaitlist(waitlist: Waitlist): void
  + submitOverrideRequest(student: Student, advisorDecision: boolean): OverrideRequest
  + dropFromCourse(student: Student): Registration?
  + addToWaitlist(student: Student): Waitlist
  + removeFromWaitlist(student: Student): Waitlist?
  + updateTermCalendar(courseID: String, startDate: Date, endDate: Date): void
  + getEnrollments(): List<Registration>
  + getWaitlists(): List<Waitlist>
  + getOverrideRequests(): List<OverrideRequest>
}

class Registration {
  - student: Student
  - course: Course
  - enrollmentStatus: boolean
  - overrideRequest: OverrideRequest?

  + Registration(student: Student, course: Course, enrollmentStatus: boolean)
  + getStudent(): Student
  + getCourse(): Course
  + getEnrollmentStatus(): boolean
  + setEnrollmentStatus(enrollmentStatus: boolean): void
  + hasOverrideRequest(): boolean
  + submitOverrideRequest(advisorDecision: boolean): OverrideRequest
}

class Waitlist {
  - student: Student
  - course: Course
  - position: int

  + Waitlist(student: Student, course: Course, position: int)
  + getStudent(): Student
  + getCourse(): Course
  + getPosition(): int
}

class OverrideRequest {
  - student: Student
  - course: Course
  - advisorDecision: boolean

  + OverrideRequest(student: Student, course: Course, advisorDecision: boolean)
}

class Term {
  - termId: String
  - startDate: Date
  - endDate: Date
  - currentTermCalendar: TermCalendar

  + Term(termId: String, startDate: Date, endDate: Date)
  + getCurrentTermCalendar(): TermCalendar
  + updateTermCalendar(courseID: String, startDate: Date, endDate: Date): void
}

class TermCalendar {
  - term: Term
  - courseId: String
  - startDate: Date
  - endDate: Date

  + TermCalendar(term: Term, courseId: String, startDate: Date, endDate: Date)
}

class Hold {
  - holdType: String
  - student: Student
  - reason: String

  + Hold(holdType: String, student: Student, reason: String)
}

class AuditDetails {
  - action: String
  - timestamp: Date
  - details: String

  + AuditDetails(action: String, timestamp: Date, details: String)
}

class Report {
  - reportType: String
  - data: List<ReportData>

  + Report(reportType: String, data: List<ReportData>)
}

Student "1" -- "0..*" Registration
Student "1" -- "0..*" Waitlist
Course "1" -- "0..*" Registration
Course "1" -- "0..*" Waitlist
Registration "1" -- "0..1" OverrideRequest
Term "1" -- "1" TermCalendar
Student "1" -- "0..*" Hold
AuditDetails "1" -- "1" System
Report "1" -- "1" System
@enduml