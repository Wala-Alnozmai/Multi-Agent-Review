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
