```java
// File: Student.java
package ucras;

import java.util.List;

public class Student {
    private String studentId;
    private String name;
    private String email;
    private List<Registration> enrollments;
    private List<Waitlist> waitlists;
    private List<Hold> holds;

    public Student(String studentId, String name, String email) {
        this.studentId = studentId;
        this.name = name;
        this.email = email;
    }

    public void addEnrollment(Registration registration) {
        enrollments.add(registration);
    }

    public void removeEnrollment(Registration registration) {
        enrollments.remove(registration);
    }

    public void addWaitlist(Waitlist waitlist) {
        waitlists.add(waitlist);
    }

    public void removeWaitlist(Waitlist waitlist) {
        waitlists.remove(waitlist);
    }

    public void applyHold(String holdType, String reason) {
        Hold hold = new Hold(holdType, this, reason);
        holds.add(hold);
    }

    public Registration registerForCourse(String courseID) {
        // Implement logic to register for a course
        return null;
    }

    public Registration dropFromCourse(String courseID) {
        // Implement logic to drop from a course
        return null;
    }

    public List<Registration> getEnrollments() {
        return enrollments;
    }

    public List<Waitlist> getWaitlists() {
        return waitlists;
    }

    public List<Hold> getHolds() {
        return holds;
    }
}

// File: Registration.java
package ucras;

public class Registration {
    private Student student;
    private Course course;
    private boolean enrollmentStatus;
    private OverrideRequest overrideRequest;

    public Registration(Student student, Course course, boolean enrollmentStatus) {
        this.student = student;
        this.course = course;
        this.enrollmentStatus = enrollmentStatus;
    }

    public Student getStudent() {
        return student;
    }

    public Course getCourse() {
        return course;
    }

    public boolean getEnrollmentStatus() {
        return enrollmentStatus;
    }

    public void setEnrollmentStatus(boolean enrollmentStatus) {
        this.enrollmentStatus = enrollmentStatus;
    }

    public boolean hasOverrideRequest() {
        return overrideRequest != null;
    }

    public OverrideRequest submitOverrideRequest(boolean advisorDecision) {
        overrideRequest = new OverrideRequest(student, course, advisorDecision);
        return overrideRequest;
    }
}

// File: Waitlist.java
package ucras;

public class Waitlist {
    private Student student;
    private Course course;
    private int position;

    public Waitlist(Student student, Course course, int position) {
        this.student = student;
        this.course = course;
        this.position = position;
    }

    public Student getStudent() {
        return student;
    }

    public Course getCourse() {
        return course;
    }

    public int getPosition() {
        return position;
    }
}

// File: Hold.java
package ucras;

public class Hold {
    private String holdType;
    private Student student;
    private String reason;

    public Hold(String holdType, Student student, String reason) {
        this.holdType = holdType;
        this.student = student;
        this.reason = reason;
    }
}

// File: OverrideRequest.java
package ucras;

public class OverrideRequest {
    private Student student;
    private Course course;
    private boolean advisorDecision;

    public OverrideRequest(Student student, Course course, boolean advisorDecision) {
        this.student = student;
        this.course = course;
        this.advisorDecision = advisorDecision;
    }
}
```

Please note that the actual implementation of the methods in the classes like `Student`, `Course`, etc. is not provided as it's not specified in the question.