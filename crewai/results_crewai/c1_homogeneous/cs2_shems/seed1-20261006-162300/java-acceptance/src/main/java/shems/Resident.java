package shems;

// File: Resident.java


public class Resident {
    private String studentID;
    private String name;
    private Preferences preferences;
    private boolean overrideAutomaticSchedule;

    public Resident(String studentID, String name) {
        this.studentID = studentID;
        this.name = name;
    }

    public String getStudentID() {
        return studentID;
    }

    public String getName() {
        return name;
    }

    public Preferences getPreferences() {
        return preferences;
    }

    public boolean isOverrideAutomaticSchedule() {
        return overrideAutomaticSchedule;
    }

    public void setOverrideAutomaticSchedule(boolean override) {
        this.overrideAutomaticSchedule = override;
    }

    public boolean registerForCourse(String courseID) {
        // Implement the logic for registering for a course
        return true;
    }
}
