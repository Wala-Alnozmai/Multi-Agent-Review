package ucras;

import java.util.*;

public class TermCalendar {
    private String termID;
    private List<String> calendarDays;
    private List<Enrollment> enrollments;
    private List<Waitlist> waitlists;

    public TermCalendar(String termID) {
        this.termID = termID;
        this.calendarDays = new ArrayList<>();
        this.enrollments = new ArrayList<>();
        this.waitlists = new ArrayList<>();
    }

    public String getTermID() {
        return termID;
    }

    public List<String> getCalendarDays() {
        return calendarDays;
    }

    public List<Enrollment> getEnrollments(String courseID) {
        // Implement get enrollments logic
        return null;
    }

    public List<Waitlist> getWaitlists(String courseID) {
        // Implement get waitlists logic
        return null;
    }

    public void addEnrollment(Enrollment enrollment) {
        // Implement add enrollment logic
    }

    public void addWaitlist(Waitlist waitlist) {
        // Implement add waitlist logic
    }
}
