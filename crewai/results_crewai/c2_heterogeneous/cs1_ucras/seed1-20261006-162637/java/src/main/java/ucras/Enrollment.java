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
