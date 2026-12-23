package ucras;

// File: Student.java


public class Student {
    private String studentID;
    private String name;
    private String major;

    public Student(String studentID, String name, String major) {
        this.studentID = studentID;
        this.name = name;
        this.major = major;
    }

    public boolean registerForCourse(String courseID) {
        // Implement registration logic here
        return true;
    }

    public boolean dropCourse(String courseID) {
        // Implement drop course logic here
        return true;
    }

    public String getStudentID() {
        return studentID;
    }

    public String getName() {
        return name;
    }

    public String getMajor() {
        return major;
    }
}
