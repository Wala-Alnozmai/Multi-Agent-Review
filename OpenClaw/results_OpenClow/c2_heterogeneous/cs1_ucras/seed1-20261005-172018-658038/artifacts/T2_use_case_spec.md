## Use Case Specifications

### UC1: Browse Course Catalog (Student)

1. **Actors:** Student
2. **Preconditions:** 
   - The student is authenticated.
   - The system is in a state where the course catalog for the upcoming term is available.
3. **Postconditions:** 
   - The student has a list of courses for the upcoming term displayed.
4. **Main Flow:**
   1. The student navigates to the course catalog browsing page.
   2. The system retrieves and displays the list of courses for the upcoming term.
5. **Alternative Flows:**
   - None.
6. **System Operations:**
   - `browseCourseCatalog():` No return type.

### UC2: View Course Details (Student)

1. **Actors:** Student
2. **Preconditions:** 
   - The student is authenticated.
   - The student has selected a course from the catalog.
3. **Postconditions:** 
   - The student views detailed information about the selected course.
4. **Main Flow:**
   1. The student clicks on a course from the catalog.
   2. The system retrieves and displays detailed information about the course, including instructor, schedule, capacity, and prerequisites.
5. **Alternative Flows:**
   - 3a: If the course does not exist, the system displays an error message.
6. **System Operations:**
   - `viewCourseDetails(courseID: String): CourseDetails`

### UC3: Register for Course (Student)

1. **Actors:** Student
2. **Preconditions:** 
   - The student is authenticated.
   - The student has selected a course from the catalog.
   - The course has available seats.
3. **Postconditions:** 
   - The student is enrolled in the course.
4. **Main Flow:**
   1. The student selects the "Register" button for the desired course.
   2. The system checks for available seats and prerequisite completion.
   3. If prerequisites are met and seats are available, the system enrolls the student in the course.
5. **Alternative Flows:**
   - 3a: If prerequisites are not met, the system displays an error message.
   - 3b: If no seats are available, the system adds the student to the waitlist.
6. **System Operations:**
   - `registerForCourse(courseID: String): EnrollmentStatus`

### UC4: Join Waitlist (Student)

1. **Actors:** Student
2. **Preconditions:** 
   - The student is authenticated.
   - The student has attempted to register for a course that is full.
3. **Postconditions:** 
   - The student is added to the waitlist for the course.
4. **Main Flow:**
   1. The system notifies the student that the course is full.
   2. The student selects the "Join Waitlist" option.
   3. The system adds the student to the waitlist for the course.
5. **Alternative Flows:**
   - None.
6. **System Operations:**
   - `joinWaitlist(courseID: String): WaitlistStatus`

### UC5: Drop Course (Student)

1. **Actors:** Student
2. **Preconditions:** 
   - The student is authenticated.
   - The student is currently enrolled in the course.
   - The drop deadline has not passed.
3. **Postconditions:** 
   - The student is removed from the course enrollment.
4. **Main Flow:**
   1. The student navigates to the course they wish to drop.
   2. The student selects the "Drop Course" option.
   3. The system confirms the drop and removes the student from the course.
5. **Alternative Flows:**
   - 3a: If the drop deadline has passed, the system notifies the student they need advisor approval.
6. **System Operations:**
   - `dropCourse(courseID: String): DropStatus`

### UC6: Request Advisor Approval (Student)

1. **Actors:** Student
2. **Preconditions:** 
   - The student is authenticated.
   - The student is attempting to drop a course after the drop deadline.
3. **Postconditions:** 
   - The student's request for a course drop is submitted to their advisor for approval.
4. **Main Flow:**
   1. The student navigates to the course they wish to drop.
   2. The student selects the "Request Advisor Approval" option.
   3. The system prompts the student to enter a reason for the drop request.
   4. The system submits the request to the student's advisor.
5. **Alternative Flows:**
   - None.
6. **System Operations:**
   - `requestAdvisorApproval(courseID: String, reason: String): ApprovalRequest`

### UC7: View Advisee Information (Faculty Advisor)

1. **Actors:** Faculty Advisor
2. **Preconditions:** 
   - The advisor is authenticated.
3. **Postconditions:** 
   - The advisor views their advisees' transcripts, planned schedules, and registration holds.
4. **Main Flow:**
   1. The advisor logs into the system and navigates to the advisee management section.
   2. The system displays a list of the advisor's advisees.
   3. The advisor selects an advisee to view their transcript, planned schedule, and registration holds.
5. **Alternative Flows:**
   - None.
6. **System Operations:**
   - `viewAdviseeInformation(adviseeID: String): AdviseeDetails`

### UC8: Approve/Deny Override Requests (Faculty Advisor)

1. **Actors:** Faculty Advisor
2. **Preconditions:** 
   - The advisor is authenticated.
   - The advisor has access to pending override requests.
3. **Postconditions:** 
   - The advisor's decision on the override request is recorded. The student is notified of the decision.
4. **Main Flow:**
   1. The advisor logs into the system and navigates to the pending override requests section.
   2. The advisor reviews each request and selects "Approve" or "Deny."
   3. The system records the decision and notifies the student.
5. **Alternative Flows:**
   - None.
6. **System Operations:**
   - `approveOverrideRequest(requestID: String): Void`
   - `denyOverrideRequest(requestID: String): Void`

### UC9: Manage Course Catalog (Registrar)

1. **Actors:** Registrar
2. **Preconditions:** 
   - The registrar is authenticated.
3. **Postconditions:** 
   - The registrar has successfully added, updated, or deactivated courses in the catalog. Enrollment caps and term calendars are set.
4. **Main Flow:**
   1. The registrar logs into the system and navigates to the course catalog management section.
   2. The registrar performs actions such as adding, updating, or deactivating courses.
   3. The registrar sets enrollment caps and publishes term calendars.
5. **Alternative Flows:**
   - None.
6. **System Operations:**
   - `addCourse(courseDetails: CourseDetails): Void`
   - `updateCourse(courseID: String, updatedDetails: CourseDetails): Void`
   - `deactivateCourse(courseID: String): Void`
   - `setEnrollmentCap(courseID: String, cap: Int): Void`
   - `publishTermCalendar(term: String, calendar: TermCalendar): Void`

### UC10: Place Registration Hold (Registrar)

1. **Actors:** Registrar
2. **Preconditions:** 
   - The registrar is authenticated.
   - The registrar has a valid reason for placing a hold.
3. **Postconditions:** 
   - A registration hold is placed on the specified student account.
4. **Main Flow:**
   1. The registrar logs into the system and navigates to student account management.
   2. The registrar selects a student and chooses to place a hold.
   3. The system places the hold on the student's account, preventing registration until resolved.
5. **Alternative Flows:**
   - None.
6. **System Operations:**
   - `placeRegistrationHold(studentID: String, reason: String): Void`

### UC11: Approve/Deny Override Requests (Registrar)

1. **Actors:** Registrar
2. **Preconditions:** 
   - The registrar is authenticated.
   - The registrar has access to pending override requests.
3. **Postconditions:** 
   - The registrar's decision on the override request is recorded. The student is notified of the decision.
4. **Main Flow:**
   1. The registrar logs into the system and navigates to the pending override requests section.
   2. The registrar reviews each request and selects "Approve" or "Deny."
   3. The system records the decision and notifies the student.
5. **Alternative Flows:**
   - None.
6. **System Operations:**
   - `approveOverrideRequest(requestID: String): Void`
   - `denyOverrideRequest(requestID: String): Void`

### UC12: Receive Notifications (Student)

1. **Actors:** Student
2. **Preconditions:** 
   - The student is authenticated.
3. **Postconditions:** 
   - The student receives email notifications regarding advisor decisions and hold changes.
4. **Main Flow:**
   1. The system detects changes in advisor decisions or registration holds.
   2. The system sends an email notification to the student.
5. **Alternative Flows:**
   - None.
6. **System Operations:**
   - `sendNotification(studentID: String, message: String): Void`

### UC13: Archive Enrollment Records (System)

1. **Actors:** System
2. **Preconditions:** 
   - The term has ended.
3. **Postconditions:** 
   - Enrollment records for the term are archived.
4. **Main Flow:**
   1. The system identifies completed terms.
   2. The system archives enrollment records for each completed term.
5. **Alternative Flows:**
   - None.
6. **System Operations:**
   - `archiveEnrollmentRecords(term: String): Void`

### UC14: Generate Utilization Reports (System)

1. **Actors:** System
2. **Preconditions:** 
   - The term has ended.
3. **Postconditions:** 
   - Utilization reports for department planning are generated.
4. **Main Flow:**
   1. The system identifies completed terms.
   2. The system generates utilization reports based on enrollment data.
5. **Alternative Flows:**
   - None.
6. **System Operations:**
   - `generateUtilizationReports(term: String): UtilizationReport`