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
