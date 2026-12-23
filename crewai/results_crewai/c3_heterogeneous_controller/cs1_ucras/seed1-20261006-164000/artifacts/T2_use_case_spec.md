## Use Case Specifications

### UC1: Browse Course Catalog (Student)

1. **Actors:** Student
2. **Preconditions:** 
   - The student is logged into the system.
   - The system is in a state where course catalog data is available for the upcoming term.
3. **Postconditions:** 
   - The student has access to a list of courses for the upcoming term.
4. **Main Flow:**
   1. The student navigates to the "Browse Course Catalog" section.
   2. The system retrieves and displays the list of courses for the upcoming term.
5. **Alternative Flows:**
   - None.
6. **System Operations:**
   - `getCourseCatalog(term: String): List<Course>`

### UC2: View Course Details (Student)

1. **Actors:** Student
2. **Preconditions:** 
   - The student is logged into the system.
   - The student has selected a course from the catalog.
3. **Postconditions:** 
   - The student has access to detailed information about the selected course.
4. **Main Flow:**
   1. The student clicks on a course from the catalog.
   2. The system retrieves and displays detailed course information, including instructor, schedule, capacity, and prerequisites.
5. **Alternative Flows:**
   - 3a: If the course does not exist, the system displays an error message.
6. **System Operations:**
   - `getCourseDetails(courseId: String): CourseDetails`

### UC3: Register for Courses (Student)

1. **Actors:** Student
2. **Preconditions:** 
   - The student is logged into the system.
   - The student has selected a course from the catalog or waitlist.
   - The student meets all prerequisites for the course (if any).
   - The course is not at capacity.
3. **Postconditions:** 
   - The student is enrolled in the selected course.
4. **Main Flow:**
   1. The student initiates the registration process for the selected course.
   2. The system checks prerequisites and enrollment status.
   3. If all conditions are met, the system enrolls the student in the course.
5. **Alternative Flows:**
   - 3a: If prerequisites are not met, the system notifies the student and prevents registration.
   - 3b: If the course is at capacity, the system notifies the student and prevents registration.
   - 3c: If there's an error during enrollment, the system notifies the student and logs the error.
6. **System Operations:**
   - `registerForCourse(studentId: String, courseId: String): Boolean`

### UC4: Drop Courses (Student)

1. **Actors:** Student
2. **Preconditions:** 
   - The student is logged into the system.
   - The student is enrolled in the course.
3. **Postconditions:** 
   - The student is removed from the course enrollment.
4. **Main Flow:**
   1. The student navigates to the course they wish to drop.
   2. The student selects the "Drop Course" option.
   3. If the drop request is within the deadline, the system removes the student from the course.
   4. If the drop request is after the deadline, the system routes the request for advisor approval.
5. **Alternative Flows:**
   - 3a: If the request is for a course after the drop deadline, the system notifies the student that advisor approval is required.
   - 3b: If the advisor approves, the system removes the student from the course.
   - 3c: If the advisor denies, the system notifies the student, and they remain enrolled.
6. **System Operations:**
   - `dropCourse(studentId: String, courseId: String): Boolean`
   - `requestAdvisorApproval(studentId: String, courseId: String): ApprovalStatus`

### UC5: Join Waitlist (Student)

1. **Actors:** Student
2. **Preconditions:** 
   - The student is logged into the system.
   - The selected course is at capacity.
3. **Postconditions:** 
   - The student is added to the waitlist for the course.
4. **Main Flow:**
   1. The student navigates to a full course.
   2. The student selects the "Join Waitlist" option.
   3. The system adds the student to the waitlist for the course.
5. **Alternative Flows:**
   - 3a: If the course has no waitlist, the system notifies the student.
6. **System Operations:**
   - `joinWaitlist(studentId: String, courseId: String): Boolean`

### UC6: Approve Overrides (Faculty Advisor)

1. **Actors:** Faculty Advisor
2. **Preconditions:** 
   - The advisor is logged into the system.
   - There are pending override requests for students.
3. **Postconditions:** 
   - The advisor's decision is recorded for each request.
4. **Main Flow:**
   1. The advisor navigates to the "Approve Overrides" section.
   2. The advisor reviews each request and makes a decision (approve or deny).
   3. The system records the advisor's decision for each request.
5. **Alternative Flows:**
   - 3a: If there are no pending requests, the system notifies the advisor.
6. **System Operations:**
   - `approveOverride(request: OverrideRequest): ApprovalStatus`
   - `denyOverride(request: OverrideRequest): Void`

### UC7: Manage Holds (Registrar)

1. **Actors:** Registrar
2. **Preconditions:** 
   - The registrar is logged into the system.
3. **Postconditions:** 
   - The registrar's hold management actions are recorded.
4. **Main Flow:**
   1. The registrar navigates to the "Manage Holds" section.
   2. The registrar selects to place or remove a hold on a student account.
   3. The system applies or removes the hold as instructed.
5. **Alternative Flows:**
   - 3a: If the registrar attempts to place a hold on an account that already has a hold, the system notifies them.
   - 3b: If the registrar attempts to remove a hold that does not exist, the system notifies them.
6. **System Operations:**
   - `placeHold(studentId: String): Boolean`
   - `removeHold(studentId: String): Boolean`

### UC8: Notify Students of Decisions (System)

1. **Actors:** System
2. **Preconditions:** 
   - There are pending override decisions or hold changes.
3. **Postconditions:** 
   - Students receive email notifications about advisor decisions or hold status changes.
4. **Main Flow:**
   1. The system identifies students affected by pending decisions or changes.
   2. The system sends email notifications to the affected students.
5. **System Operations:**
   - `sendNotificationEmail(studentId: String, message: String): Void`

### UC9: Manage Course Catalog (Registrar)

1. **Actors:** Registrar
2. **Preconditions:** 
   - The registrar is logged into the system.
3. **Postconditions:** 
   - Course catalog data is updated as instructed by the registrar.
4. **Main Flow:**
   1. The registrar navigates to the "Manage Course Catalog" section.
   2. The registrar performs actions to add, update, or deactivate courses, set enrollment caps, and publish term calendars.
   3. The system applies the changes to the course catalog.
5. **Alternative Flows:**
   - 3a: If the registrar attempts to update a course that does not exist, the system notifies them.
6. **System Operations:**
   - `addCourse(course: Course): Boolean`
   - `updateCourse(course: Course): Boolean`
   - `deactivateCourse(courseId: String): Boolean`
   - `setEnrollmentCap(courseId: String, cap: Int): Boolean`
   - `publishTermCalendar(term: String, calendar: TermCalendar): Boolean`

### UC10: Audit Logging (System)

1. **Actors:** System
2. **Preconditions:** 
   - There are actions requiring audit logging (override decisions, hold changes).
3. **Postconditions:** 
   - All critical actions are logged for audit purposes.
4. **Main Flow:**
   1. The system automatically logs override decisions and hold changes.
5. **System Operations:**
   - `logAudit(action: String, details: AuditDetails): Void`

### UC11: Generate Utilization Reports (System)

1. **Actors:** System
2. **Preconditions:** 
   - The end of term has been reached.
3. **Postconditions:** 
   - Utilization reports on course enrollment and waitlist statistics are generated.
4. **Main Flow:**
   1. The system identifies courses at the end of term.
   2. The system generates reports on enrollment and waitlist data for each course.
5. **System Operations:**
   - `generateUtilizationReport(): Report`