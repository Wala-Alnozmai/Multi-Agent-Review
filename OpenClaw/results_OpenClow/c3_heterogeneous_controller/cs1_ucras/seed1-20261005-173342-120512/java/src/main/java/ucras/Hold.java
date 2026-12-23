package ucras;

// File: Hold.java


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
