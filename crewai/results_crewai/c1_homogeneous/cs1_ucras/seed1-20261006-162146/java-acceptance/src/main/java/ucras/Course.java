package ucras;

// File: Course.java


import java.util.List;

public class Course {
    private String courseID;
    private String name;
    private int credits;
    private List<Course> prerequisites;
    private int capacity;

    public Course(String courseID, String name, int credits, int capacity) {
        this.courseID = courseID;
        this.name = name;
        this.credits = credits;
        this.capacity = capacity;
        this.prerequisites = new java.util.ArrayList<>();
    }

    public boolean registerStudent(Student student) {
        // Implement registration logic here
        return true;
    }

    public boolean dropStudent(Student student) {
        // Implement drop student logic here
        return true;
    }

    public boolean isCourseAvailable() {
        // Implement availability logic here
        return true;
    }

    public boolean addPrerequisite(String courseID, Course prerequisite) {
        // Implement prerequisite addition logic here
        return true;
    }

    public String getCourseID() {
        return courseID;
    }

    public String getName() {
        return name;
    }

    public int getCredits() {
        return credits;
    }

    public List<Course> getPrerequisites() {
        return prerequisites;
    }

    public int getCapacity() {
        return capacity;
    }
}
