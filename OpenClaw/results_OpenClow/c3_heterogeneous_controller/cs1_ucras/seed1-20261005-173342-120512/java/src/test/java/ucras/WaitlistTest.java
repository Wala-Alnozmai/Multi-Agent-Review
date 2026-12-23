package ucras;

// File: WaitlistTest.java


import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class WaitlistTest {
    private Student student;
    private Course course;
    private Waitlist waitlist;

    @BeforeEach
    public void setUp() {
        student = new Student("12345", "John Doe", "john.doe@example.com");
        course = new Course("CS101", "Introduction to Computer Science");
        waitlist = new Waitlist(student, course, 1);
    }

    @Test
    public void testGetStudent_Success() {
        assertEquals(student, waitlist.getStudent());
    }

    @Test
    public void testGetCourse_Success() {
        assertEquals(course, waitlist.getCourse());
    }

    @Test
    public void testGetPosition_Success() {
        assertEquals(1, waitlist.getPosition());
    }
}
