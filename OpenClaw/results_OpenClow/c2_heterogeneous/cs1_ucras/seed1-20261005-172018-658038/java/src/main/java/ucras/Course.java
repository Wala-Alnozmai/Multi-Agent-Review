package ucras;

import java.util.*;

public class Course {
    private String courseID;
    private String courseName;
    private String instructor;
    private String schedule;
    private int capacity;
    private List<String> prerequisites;
    private List<Enrollment> enrollments;
    private List<Waitlist> waitlists;

    public Course(String courseID, String courseName, String instructor, String schedule, int capacity, List<String> prerequisites) {
        this.courseID = courseID;
        this.courseName = courseName;
        this.instructor = instructor;
        this.schedule = schedule;
        this.capacity = capacity;
        this.prerequisites = prerequisites;
        this.enrollments = new ArrayList<>();
        this.waitlists = new ArrayList<>();
    }

    public String getCourseID() {
        return courseID;
    }

    public String getCourseName() {
        return courseName;
    }

    public String getInstructor() {
        return instructor;
    }

    public String getSchedule() {
        return schedule;
    }

    public int getCapacity() {
        return capacity;
    }

    public List<String> getPrerequisites() {
        return prerequisites;
    }

    public List<Enrollment> getEnrollments(String termID) {
        // Implement get enrollments logic
        return null;
    }

    public List<Waitlist> getWaitlists(String termID) {
        // Implement get waitlists logic
        return null;
    }

    public boolean isEnrolled(String studentID) {
        // Implement is enrolled logic
        return false;
    }

    public boolean isOnWaitlist(String studentID) {
        // Implement is on waitlist logic
        return false;
    }
}
