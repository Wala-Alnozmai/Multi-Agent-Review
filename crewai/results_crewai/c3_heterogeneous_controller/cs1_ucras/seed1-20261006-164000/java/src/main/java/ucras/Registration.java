package ucras;

// File: Registration.java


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
