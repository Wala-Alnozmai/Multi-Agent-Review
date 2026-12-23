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
