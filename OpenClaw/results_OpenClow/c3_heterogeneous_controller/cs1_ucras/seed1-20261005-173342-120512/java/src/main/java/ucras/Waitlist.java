package ucras;

// File: Waitlist.java


public class Waitlist {
    private Student student;
    private Course course;
    private int position;

    public Waitlist(Student student, Course course, int position) {
        this.student = student;
        this.course = course;
        this.position = position;
    }

    public Student getStudent() {
        return student;
    }

    public Course getCourse() {
        return course;
    }

    public int getPosition() {
        return position;
    }
}
