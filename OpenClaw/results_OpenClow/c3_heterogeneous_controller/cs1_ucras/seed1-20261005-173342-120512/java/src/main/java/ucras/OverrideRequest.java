package ucras;

// File: OverrideRequest.java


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
