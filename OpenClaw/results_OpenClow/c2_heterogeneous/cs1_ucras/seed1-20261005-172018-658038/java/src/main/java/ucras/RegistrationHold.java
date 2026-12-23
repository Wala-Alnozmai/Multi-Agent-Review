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
