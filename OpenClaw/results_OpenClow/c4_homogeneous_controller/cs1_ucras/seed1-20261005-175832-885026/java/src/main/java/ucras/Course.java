package ucras;

import java.util.List;
import java.util.Date;

public class Course {
    private String courseID;
    private String instructor;
    private Date schedule;
    private int capacity;
    private List<Course> prerequisites;

    public Course(String courseID, String instructor, Date schedule, int capacity) {
        this.courseID = courseID;
        this.instructor = instructor;
        this.schedule = schedule;
        this.capacity = capacity;
        this.prerequisites = List.of();
    }

    public String getCourseID() {
        return courseID;
    }

    public String getInstructor() {
        return instructor;
    }

    public Date getSchedule() {
        return schedule;
    }

    public int getCapacity() {
        return capacity;
    }

    public List<Course> getPrerequisites() {
        return prerequisites;
    }

    public boolean enrollStudent(Student student) {
        // Implement student enrollment logic here
        return true;
    }

    public boolean isFull() {
        // Implement course fullness check logic here
        return true;
    }

    public List<Course> getCoursePrerequisites(String courseID) {
        // Implement course prerequisites retrieval logic here
        return List.of(new Course("CourseID"));
    }
}

// File: ucras/Advisor.java
package ucras;
