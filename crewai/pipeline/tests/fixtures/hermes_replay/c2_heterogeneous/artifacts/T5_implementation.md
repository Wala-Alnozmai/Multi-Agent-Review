## Code: Student.java
```java
package ucras;

import java.util.*;

public class Student {
    private String studentID;
    private String name;
    private String email;

    public Student(String studentID, String name, String email) {
        this.studentID = studentID;
        this.name = name;
        this.email = email;
    }

    public String getStudentID() {
        return studentID;
    }

    public void setStudentID(String studentID) {
        this.studentID = studentID;
    }

    public String getStudentName() {
        return name;
    }

    public void setStudentName(String name) {
        this.name = name;
    }

    public String getStudentEmail() {
        return email;
    }

    public void setStudentEmail(String email) {
        this.email = email;
    }

    public Enrollment enroll(String courseID) {
        // Implement enrollment logic
        return null;
    }

    public Enrollment getEnrollment(String enrollmentID) {
        // Implement get enrollment logic
        return null;
    }

    public RegistrationHold hasRegistrationHold(String holdReason) {
        // Implement has registration hold logic
        return null;
    }

    public RegistrationHold getRegistrationHold(String registrationHoldID) {
        // Implement get registration hold logic
        return null;
    }
}
```

## Code: Course.java
```java
package ucras;

import java.util.*;

public class Course {
    private String courseID;
    private String courseName;
    private String instructor;
    private String schedule;
    private int capacity;
    private List<String> prerequisites;
    private List<Enrollment> enrollments;
    private List<Waitlist> waitlists;

    public Course(String courseID, String courseName, String instructor, String schedule, int capacity, List<String> prerequisites) {
        this.courseID = courseID;
        this.courseName = courseName;
        this.instructor = instructor;
        this.schedule = schedule;
        this.capacity = capacity;
        this.prerequisites = prerequisites;
        this.enrollments = new ArrayList<>();
        this.waitlists = new ArrayList<>();
    }

    public String getCourseID() {
        return courseID;
    }

    public String getCourseName() {
        return courseName;
    }

    public String getInstructor() {
        return instructor;
    }

    public String getSchedule() {
        return schedule;
    }

    public int getCapacity() {
        return capacity;
    }

    public List<String> getPrerequisites() {
        return prerequisites;
    }

    public List<Enrollment> getEnrollments(String termID) {
        // Implement get enrollments logic
        return null;
    }

    public List<Waitlist> getWaitlists(String termID) {
        // Implement get waitlists logic
        return null;
    }

    public boolean isEnrolled(String studentID) {
        // Implement is enrolled logic
        return false;
    }

    public boolean isOnWaitlist(String studentID) {
        // Implement is on waitlist logic
        return false;
    }
}
```

## Code: Enrollment.java
```java
package ucras;

public class Enrollment {
    private String enrollmentID;
    private Student student;
    private Course course;
    private TermCalendar termCalendar;
    private EnrollmentStatus enrollmentStatus;

    public Enrollment(String enrollmentID, String studentID, String courseID, String termID, EnrollmentStatus enrollmentStatus) {
        this.enrollmentID = enrollmentID;
        // Implement set student and course logic
        this.termCalendar = new TermCalendar(termID);
        this.enrollmentStatus = enrollmentStatus;
    }

    public String getEnrollmentID() {
        return enrollmentID;
    }

    public Student getStudent() {
        return student;
    }

    public void setStudent(Student student) {
        this.student = student;
    }

    public Course getCourse() {
        return course;
    }

    public void setCourse(Course course) {
        this.course = course;
    }

    public TermCalendar getTermCalendar() {
        return termCalendar;
    }

    public void setTermCalendar(TermCalendar termCalendar) {
        this.termCalendar = termCalendar;
    }

    public EnrollmentStatus getEnrollmentStatus() {
        return enrollmentStatus;
    }

    public void setEnrollmentStatus(EnrollmentStatus enrollmentStatus) {
        this.enrollmentStatus = enrollmentStatus;
    }
}
```

## Code: Waitlist.java
```java
package ucras;

public class Waitlist {
    private String waitlistID;
    private Student student;
    private Course course;
    private TermCalendar termCalendar;
    private WaitlistStatus waitlistStatus;

    public Waitlist(String waitlistID, String studentID, String courseID, String termID, WaitlistStatus waitlistStatus) {
        this.waitlistID = waitlistID;
        // Implement set student and course logic
        this.termCalendar = new TermCalendar(termID);
        this.waitlistStatus = waitlistStatus;
    }

    public String getWaitlistID() {
        return waitlistID;
    }

    public Student getStudent() {
        return student;
    }

    public void setStudent(Student student) {
        this.student = student;
    }

    public Course getCourse() {
        return course;
    }

    public void setCourse(Course course) {
        this.course = course;
    }

    public TermCalendar getTermCalendar() {
        return termCalendar;
    }

    public void setTermCalendar(TermCalendar termCalendar) {
        this.termCalendar = termCalendar;
    }

    public WaitlistStatus getWaitlistStatus() {
        return waitlistStatus;
    }

    public void setWaitlistStatus(WaitlistStatus waitlistStatus) {
        this.waitlistStatus = waitlistStatus;
    }
}
```

## Code: TermCalendar.java
```java
package ucras;

import java.util.*;

public class TermCalendar {
    private String termID;
    private List<String> calendarDays;
    private List<Enrollment> enrollments;
    private List<Waitlist> waitlists;

    public TermCalendar(String termID) {
        this.termID = termID;
        this.calendarDays = new ArrayList<>();
        this.enrollments = new ArrayList<>();
        this.waitlists = new ArrayList<>();
    }

    public String getTermID() {
        return termID;
    }

    public List<String> getCalendarDays() {
        return calendarDays;
    }

    public List<Enrollment> getEnrollments(String courseID) {
        // Implement get enrollments logic
        return null;
    }

    public List<Waitlist> getWaitlists(String courseID) {
        // Implement get waitlists logic
        return null;
    }

    public void addEnrollment(Enrollment enrollment) {
        // Implement add enrollment logic
    }

    public void addWaitlist(Waitlist waitlist) {
        // Implement add waitlist logic
    }
}
```

## Code: RegistrationHold.java
```java
package ucras;

public class RegistrationHold {
    private String registrationHoldID;
    private Student student;
    private String holdReason;

    public RegistrationHold(String registrationHoldID, String studentID, String holdReason) {
        this.registrationHoldID = registrationHoldID;
        // Implement set student logic
        this.holdReason = holdReason;
    }

    public String getRegistrationHoldID() {
        return registrationHoldID;
    }

    public Student getStudent() {
        return student;
    }

    public void setStudent(Student student) {
        this.student = student;
    }

    public String getHoldReason() {
        return holdReason;
    }

    public void setHoldReason(String holdReason) {
        this.holdReason = holdReason;
    }
}
```

## Code: ApprovalRequest.java
```java
package ucras;

public class ApprovalRequest {
    private String approvalRequestID;
    private Student student;
    private Course course;
    private String reason;
    private ApprovalDecision advisorDecision;
    private TermCalendar termCalendar;

    public ApprovalRequest(String approvalRequestID, String studentID, String courseID, String reason, ApprovalDecision advisorDecision) {
        this.approvalRequestID = approvalRequestID;
        // Implement set student and course logic
        this.reason = reason;
        this.advisorDecision = advisorDecision;
        this.termCalendar = new TermCalendar(termID);
    }

    public String getApprovalRequestID() {
        return approvalRequestID;
    }

    public Student getStudent() {
        return student;
    }

    public void setStudent(Student student) {
        this.student = student;
    }

    public Course getCourse() {
        return course;
    }

    public void setCourse(Course course) {
        this.course = course;
    }

    public String getReason() {
        return reason;
    }

    public void setReason(String reason) {
        this.reason = reason;
    }

    public ApprovalDecision getAdvisorDecision() {
        return advisorDecision;
    }

    public void setAdvisorDecision(ApprovalDecision advisorDecision) {
        this.advisorDecision = advisorDecision;
    }

    public TermCalendar getTermCalendar() {
        return termCalendar;
    }

    public void setTermCalendar(TermCalendar termCalendar) {
        this.termCalendar = termCalendar;
    }
}
```

Please note that the logic for each method is not implemented as it depends on the specific business rules and logic of your application.