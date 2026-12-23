package ucras;

// File: Student.java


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
