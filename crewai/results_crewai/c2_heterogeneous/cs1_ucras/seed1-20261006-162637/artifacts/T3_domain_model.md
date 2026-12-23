Domain Classes:
- Student: studentID, name, email
- Course: courseID, courseName, instructor, schedule, capacity, prerequisites
- Enrollment: student, course, enrollmentStatus
- Waitlist: student, course, waitlistStatus
- Term: termID, startDate, endDate
- TermCalendar: term, calendarDays
- RegistrationHold: student, holdReason
- ApprovalRequest: student, course, reason, advisorDecision

Associations:
- Student -- Enrollment : enrolled in (1, 0..*)
- Student -- Waitlist : on waitlist (1, 0..*)
- Course -- Enrollment : offered by (1, *)
- Course -- Waitlist : has waitlist (1, 0..*)
- Student -- RegistrationHold : has hold (1, 1)
- ApprovalRequest -- Student : request for (1, 1)
- Term -- TermCalendar : has calendar (1, 1)

UML Domain Model (PlantUML):
@startuml
class Student
class Course
class Enrollment
class Waitlist
class Term
class TermCalendar
class RegistrationHold
class ApprovalRequest

Student -- Enrollment : enrolled in
Student -- Waitlist : on waitlist
Course -- Enrollment : offered by
Course -- Waitlist : has waitlist
Student -- RegistrationHold : has hold
ApprovalRequest -- Student : request for
Term -- TermCalendar : has calendar
@enduml