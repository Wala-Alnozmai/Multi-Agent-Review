**Part 1 — UML Sequence Diagrams**

1. Student Enrollment
```plantuml
@startuml
hide empty message

Student(studentID, name, email) -- Enrollment(courseID, studentID) : enroll(courseID: String): Enrollment
Enrollment -- Student(studentID) : setStudent(student: Student): void
Enrollment -- Course(courseID) : setCourse(course: Course): void
Enrollment -- TermCalendar(termID) : addEnrollment(enrollment: Enrollment): void

Student(studentID) -- Enrollment(enrollmentID) : getEnrollment(enrollmentID: String): Enrollment
Enrollment(enrollmentID) -- Course(courseID) : getCourse(): Course
Enrollment(enrollmentID) -- Student(studentID) : getStudent(): Student
Enrollment(enrollmentID) -- TermCalendar(termID) : getTermCalendar(): TermCalendar
@enduml
```

2. Student Waitlist
```plantuml
@startuml
hide empty message

Student(studentID, name, email) -- Waitlist(courseID, studentID) : addToWaitlist(courseID: String): Waitlist
Waitlist -- Student(studentID) : setStudent(student: Student): void
Waitlist -- Course(courseID) : setCourse(course: Course): void
Waitlist -- TermCalendar(termID) : addWaitlist(waitlist: Waitlist): void

Student(studentID) -- Waitlist(waitlistID) : getWaitlist(waitlistID: String): Waitlist
Waitlist(waitlistID) -- Course(courseID) : getCourse(): Course
Waitlist(waitlistID) -- Student(studentID) : getStudent(): Student
Waitlist(waitlistID) -- TermCalendar(termID) : getTermCalendar(): TermCalendar
```

3. Course Enrollment
```plantuml
@startuml
hide empty message

Course(courseID, courseName, instructor, schedule, capacity, prerequisites) -- Enrollment(studentID, courseID) : isEnrolled(studentID: String): boolean
Course(courseID) -- Enrollment(enrollmentID) : getEnrollment(enrollmentID: String): Enrollment
Course(courseID) -- TermCalendar(termID) : getEnrollments(termID: String): List<Enrollment>
```

4. Course Waitlist
```plantuml
@startuml
hide empty message

Course(courseID, courseName, instructor, schedule, capacity, prerequisites) -- Waitlist(studentID, courseID) : isOnWaitlist(studentID: String): boolean
Course(courseID) -- Waitlist(waitlistID) : getWaitlist(waitlistID: String): Waitlist
Course(courseID) -- TermCalendar(termID) : getWaitlists(termID: String): List<Waitlist>
```

5. Student Registration Hold
```plantuml
@startuml
hide empty message

Student(studentID, name, email) -- RegistrationHold(holdReason) : hasRegistrationHold(holdReason: String): RegistrationHold
Student(studentID) -- RegistrationHold(registrationHoldID) : getRegistrationHold(registrationHoldID: String): RegistrationHold
```

6. ApprovalRequest
```plantuml
@startuml
hide empty message

Student(studentID, name, email) -- ApprovalRequest(courseID, studentID, reason, advisorDecision) : submitApprovalRequest(courseID: String, reason: String): ApprovalRequest
Student(studentID) -- ApprovalRequest(approvalRequestID) : getApprovalRequest(approvalRequestID: String): ApprovalRequest
ApprovalRequest(approvalRequestID) -- Student(studentID) : getStudent(): Student
ApprovalRequest(approvalRequestID) -- Course(courseID) : getCourse(): Course
```

**Part 2 — Design Class Diagram**

```plantuml
@startuml
hide empty message

class Student {
  -studentID: String
  -name: String
  -email: String

  +Student(studentID: String, name: String, email: String)
  +getStudentID(): String
  +setStudentID(studentID: String): void
  +getStudentName(): String
  +setStudentName(name: String): void
  +getStudentEmail(): String
  +setStudentEmail(email: String): void

  +enroll(courseID: String): Enrollment
  +getEnrollment(enrollmentID: String): Enrollment
  +hasRegistrationHold(holdReason: String): RegistrationHold
  +getRegistrationHold(registrationHoldID: String): RegistrationHold
}

class Course {
  -courseID: String
  -courseName: String
  -instructor: String
  -schedule: String
  -capacity: int
  -prerequisites: List<String>
  -enrollments: List<Enrollment>
  -waitlists: List<Waitlist>

  +Course(courseID: String, courseName: String, instructor: String, schedule: String, capacity: int, prerequisites: List<String>)
  +getCourseID(): String
  +getCourseName(): String
  +getInstructor(): String
  +getSchedule(): String
  +getCapacity(): int
  +getPrerequisites(): List<String>
  +getEnrollments(termID: String): List<Enrollment>
  +getWaitlists(termID: String): List<Waitlist>
  +isEnrolled(studentID: String): boolean
  +isOnWaitlist(studentID: String): boolean
}

class Enrollment {
  -enrollmentID: String
  -student: Student
  -course: Course
  -termCalendar: TermCalendar
  -enrollmentStatus: EnrollmentStatus

  +Enrollment(studentID: String, courseID: String, termID: String, enrollmentStatus: EnrollmentStatus)
  +getEnrollmentID(): String
  +getStudent(): Student
  +setStudent(student: Student): void
  +getCourse(): Course
  +setCourse(course: Course): void
  +getTermCalendar(): TermCalendar
  +setTermCalendar(termCalendar: TermCalendar): void
  +getEnrollmentStatus(): EnrollmentStatus
  +setEnrollmentStatus(enrollmentStatus: EnrollmentStatus): void
}

class Waitlist {
  -waitlistID: String
  -student: Student
  -course: Course
  -termCalendar: TermCalendar
  -waitlistStatus: WaitlistStatus

  +Waitlist(studentID: String, courseID: String, termID: String, waitlistStatus: WaitlistStatus)
  +getWaitlistID(): String
  +getStudent(): Student
  +setStudent(student: Student): void
  +getCourse(): Course
  +setCourse(course: Course): void
  +getTermCalendar(): TermCalendar
  +setTermCalendar(termCalendar: TermCalendar): void
  +getWaitlistStatus(): WaitlistStatus
  +setWaitlistStatus(waitlistStatus: WaitlistStatus): void
}

class TermCalendar {
  -termID: String
  -calendarDays: List<String>
  -enrollments: List<Enrollment>
  -waitlists: List<Waitlist>

  +TermCalendar(termID: String)
  +getTermID(): String
  +getCalendarDays(): List<String>
  +getEnrollments(courseID: String): List<Enrollment>
  +getWaitlists(courseID: String): List<Waitlist>
  +addEnrollment(enrollment: Enrollment): void
  +addWaitlist(waitlist: Waitlist): void
}

class RegistrationHold {
  -registrationHoldID: String
  -student: Student
  -holdReason: String

  +RegistrationHold(studentID: String, holdReason: String)
  +getRegistrationHoldID(): String
  +getStudent(): Student
  +setStudent(student: Student): void
  +getHoldReason(): String
  +setHoldReason(holdReason: String): void
}

class ApprovalRequest {
  -approvalRequestID: String
  -student: Student
  -course: Course
  -reason: String
  -advisorDecision: ApprovalDecision
  -termCalendar: TermCalendar

  +ApprovalRequest(studentID: String, courseID: String, reason: String, advisorDecision: ApprovalDecision)
  +getApprovalRequestID(): String
  +getStudent(): Student
  +setStudent(student: Student): void
  +getCourse(): Course
  +setCourse(course: Course): void
  +getReason(): String
  +setReason(reason: String): void
  +getAdvisorDecision(): ApprovalDecision
  +setAdvisorDecision(advisorDecision: ApprovalDecision): void
  +getTermCalendar(): TermCalendar
  +setTermCalendar(termCalendar: TermCalendar): void
}

Student -- Enrollment : enrolled in
Student -- Waitlist : on waitlist
Course -- Enrollment : offered by
Course -- Waitlist : has waitlist
Student -- RegistrationHold : has hold
ApprovalRequest -- Student : request for
TermCalendar -- Enrollment : has enrollment
TermCalendar -- Waitlist : has waitlist
@enduml
```