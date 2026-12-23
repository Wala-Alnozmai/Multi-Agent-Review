package ucras;

import java.util.List;
import java.util.Date;

public class Student {
    private String studentID;
    private String courseID;

    public Student(String studentID, String courseID) {
        this.studentID = studentID;
        this.courseID = courseID;
    }

    public String getStudentID() {
        return studentID;
    }

    public String getCourseID() {
        return courseID;
    }

    public boolean registerForCourse(String courseID) {
        // Implement registration logic here
        return true;
    }

    public Date getCourseSchedule(String courseID) {
        // Implement course schedule retrieval logic here
        return new Date();
    }

    public boolean isCourseFull(String courseID) {
        // Implement course fullness check logic here
        return true;
    }

    public Advisor getAdvisor() {
        // Implement advisor retrieval logic here
        return new Advisor("AdvisorID");
    }

    public List<Course> getCoursePrerequisites(String courseID) {
        // Implement course prerequisites retrieval logic here
        return List.of(new Course("CourseID"));
    }
}

// File: ucras/Course.java
package ucras;

import java.util.Date;
import java.util.List;
