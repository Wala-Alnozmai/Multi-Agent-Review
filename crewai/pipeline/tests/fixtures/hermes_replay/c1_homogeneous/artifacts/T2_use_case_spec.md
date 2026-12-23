**UC1: Browse Course Catalog**

* Use Case ID: UC1
* Use Case Name: Browse Course Catalog
* Actors involved: Student
* Preconditions: The system is initialized, and the student has a valid university single sign-on service account.
* Postconditions: The student has viewed the course catalog for the upcoming term.
* Main Flow:
    1. The student initiates the "Browse Course Catalog" use case.
    2. The system displays the course catalog for the upcoming term.
    3. The student views the course catalog.
* Alternative Flows:
    None
* System Operations:
    browseCourseCatalog(): void

**UC2: View Course Details**

* Use Case ID: UC2
* Use Case Name: View Course Details
* Actors involved: Student
* Preconditions: The student has viewed the course catalog, and the course details are available.
* Postconditions: The student has viewed the course details (instructor, schedule, capacity, prerequisites).
* Main Flow:
    1. The student initiates the "View Course Details" use case.
    2. The system displays the course details (instructor, schedule, capacity, prerequisites).
    3. The student views the course details.
* Alternative Flows:
    None
* System Operations:
    viewCourseDetails(courseId: String): void

**UC3: Register for Course**

* Use Case ID: UC3
* Use Case Name: Register for Course
* Actors involved: Student
* Preconditions: The student has viewed the course catalog, and the course is available for registration.
* Postconditions: The student has registered for the course.
* Main Flow:
    1. The student initiates the "Register for Course" use case.
    2. The system verifies the student's eligibility to register for the course.
    3. The system registers the student for the course.
    4. The system updates the course enrollment status.
* Alternative Flows:
    3a: If the course is full, the system displays an error message.
* System Operations:
    registerForCourse(courseId: String): void

**UC4: Enforce Prerequisites**

* Use Case ID: UC4
* Use Case Name: Enforce Prerequisites
* Actors involved: System
* Preconditions: The student has registered for a course, and the course has prerequisites.
* Postconditions: The system has enforced the prerequisites.
* Main Flow:
    1. The system detects that the student has registered for a course with prerequisites.
    2. The system verifies the student's eligibility to meet the prerequisites.
    3. The system enforces the prerequisites.
* Alternative Flows:
    None
* System Operations:
    enforcePrerequisites(studentId: String, courseId: String): void

**UC5: Drop Course**

* Use Case ID: UC5
* Use Case Name: Drop Course
* Actors involved: Student
* Preconditions: The student has registered for a course, and the drop deadline has not passed.
* Postconditions: The student has dropped the course.
* Main Flow:
    1. The student initiates the "Drop Course" use case.
    2. The system verifies the student's eligibility to drop the course.
    3. The system drops the student from the course.
    4. The system updates the course enrollment status.
* Alternative Flows:
    None
* System Operations:
    dropCourse(courseId: String): void

**UC6: Submit Override Request**

* Use Case ID: UC6
* Use Case Name: Submit Override Request
* Actors involved: Student
* Preconditions: The student has registered for a course, and the course has prerequisites or enrollment limitations.
* Postconditions: The student has submitted an override request.
* Main Flow:
    1. The student initiates the "Submit Override Request" use case.
    2. The system displays the override request form.
    3. The student submits the override request.
* Alternative Flows:
    None
* System Operations:
    submitOverrideRequest(studentId: String, courseId: String, requestType: String): void

**UC7: View Advisee Information**

* Use Case ID: UC7
* Use Case Name: View Advisee Information
* Actors involved: Advisor
* Preconditions: The advisor has access to their advisees' information.
* Postconditions: The advisor has viewed their advisees' transcripts, planned schedules, and registration holds.
* Main Flow:
    1. The advisor initiates the "View Advisee Information" use case.
    2. The system displays the advisee's information.
    3. The advisor views the advisee's information.
* Alternative Flows:
    None
* System Operations:
    viewAdviseeInformation(adviseeId: String): void

**UC8: Approve/Deny Override Request**

* Use Case ID: UC8
* Use Case Name: Approve/Deny Override Request
* Actors involved: Advisor
* Preconditions: The advisor has received an override request.
* Postconditions: The advisor has approved or denied the override request.
* Main Flow:
    1. The advisor initiates the "Approve/Deny Override Request" use case.
    2. The system displays the override request.
    3. The advisor approves or denies the override request.
* Alternative Flows:
    None
* System Operations:
    approveDenyOverrideRequest(requestId: String, approvalStatus: String): void

**UC9: Manage Course Catalog**

* Use Case ID: UC9
* Use Case Name: Manage Course Catalog
* Actors involved: Registrar
* Preconditions: The registrar has access to the course catalog.
* Postconditions: The course catalog has been updated.
* Main Flow:
    1. The registrar initiates the "Manage Course Catalog" use case.
    2. The system displays the course catalog.
    3. The registrar updates the course catalog.
* Alternative Flows:
    None
* System Operations:
    manageCourseCatalog(): void

**UC10: Set Enrollment Cap**

* Use Case ID: UC10
* Use Case Name: Set Enrollment Cap
* Actors involved: Registrar
* Preconditions: The registrar has access to the course enrollment settings.
* Postconditions: The enrollment cap has been set.
* Main Flow:
    1. The registrar initiates the "Set Enrollment Cap" use case.
    2. The system displays the enrollment cap settings.
    3. The registrar sets the enrollment cap.
* Alternative Flows:
    None
* System Operations:
    setEnrollmentCap(courseId: String, cap: Integer): void

**UC11: Place Registration Hold**

* Use Case ID: UC11
* Use Case Name: Place Registration Hold
* Actors involved: Registrar
* Preconditions: The registrar has access to the student registration settings.
* Postconditions: The registration hold has been placed.
* Main Flow:
    1. The registrar initiates the "Place Registration Hold" use case.
    2. The system displays the registration hold settings.
    3. The registrar places the registration hold.
* Alternative Flows:
    None
* System Operations:
    placeRegistrationHold(studentId: String): void

**UC12: Authenticate**

* Use Case ID: UC12
* Use Case Name: Authenticate
* Actors involved: Faculty and registrar staff
* Preconditions: The user has a valid university credential.
* Postconditions: The user has authenticated.
* Main Flow:
    1. The user initiates the "Authenticate" use case.
    2. The system verifies the user's credential.
    3. The system authenticates the user.
* Alternative Flows:
    None
* System Operations:
    authenticate(username: String, password: String): void

**UC13: Log Override Decisions**

* Use Case ID: UC13
* Use Case Name: Log Override Decisions
* Actors involved: System
* Preconditions: The system has received an override request.
* Postconditions: The override decision has been logged.
* Main Flow:
    1. The system detects an override request.
    2. The system logs the override decision.
* Alternative Flows:
    None
* System Operations:
    logOverrideDecision(requestId: String, decision: String): void

**UC14: Archive Enrollment Records**

* Use Case ID: UC14
* Use Case Name: Archive Enrollment Records
* Actors involved: System
* Preconditions: The term has ended.
* Postconditions: The enrollment records have been archived.
* Main Flow:
    1. The system detects the end of the term.
    2. The system archives the enrollment records.
* Alternative Flows:
    None
* System Operations:
    archiveEnrollmentRecords(): void

**UC15: Generate Utilization Reports**

* Use Case ID: UC15
* Use Case Name: Generate Utilization Reports
* Actors involved: System
* Preconditions: The system has archived enrollment records.
* Postconditions: The utilization reports have been generated.
* Main Flow:
    1. The system detects the need to generate utilization reports.
    2. The system generates the utilization reports.
* Alternative Flows:
    None
* System Operations:
    generateUtilizationReports(): void