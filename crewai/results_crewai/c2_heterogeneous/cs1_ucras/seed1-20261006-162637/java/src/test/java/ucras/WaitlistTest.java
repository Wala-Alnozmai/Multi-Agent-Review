package ucras;

import org.junit.jupiter.api.*;
import static org.junit.jupiter.api.Assertions.*;

public class WaitlistTest {
    private Waitlist waitlist;
    private Student student;
    private Course course;

    @BeforeEach
    public void setUp() {
        student = new Student("12345", "John Doe", "john.doe@example.com");
        course = new Course("CS103", "Data Structures", "Dr. Smith", "MWF 10:00 AM", 30, Arrays.asList("CS101", "CS102"));
        waitlist = new Waitlist("W12345", "12345", "CS103", "Fall2023", WaitlistStatus.ON_WAITLIST);
    }

    @Test
    public void testGetWaitlistID() {
        assertEquals("W12345", waitlist.getWaitlistID());
    }

    @Test
    public void testGetStudent() {
        assertEquals(student, waitlist.getStudent());
    }

    @Test
    public void testSetStudent() {
        Student newStudent = new Student("54321", "Jane Doe", "jane.doe@example.com");
        waitlist.setStudent(newStudent);
        assertEquals(newStudent, waitlist.getStudent());
    }

    @Test
    public void testGetCourse() {
        assertEquals(course, waitlist.getCourse());
    }

    @Test
    public void testSetCourse() {
        Course newCourse = new Course("CS104", "Algorithms", "Dr. Johnson", "TTh 10:00 AM", 25, Arrays.asList("CS103"));
        waitlist.setCourse(newCourse);
        assertEquals(newCourse, waitlist.getCourse());
    }

    @Test
    public void testGetTermCalendar() {
        assertNotNull(waitlist.getTermCalendar());
    }

    @Test
    public void testSetTermCalendar() {
        TermCalendar newTermCalendar = new TermCalendar("Spring2024");
        waitlist.setTermCalendar(newTermCalendar);
        assertEquals(newTermCalendar, waitlist.getTermCalendar());
    }

    @Test
    public void testGetWaitlistStatus() {
        assertEquals(WaitlistStatus.ON_WAITLIST, waitlist.getWaitlistStatus());
    }

    @Test
    public void testSetWaitlistStatus() {
        waitlist.setWaitlistStatus(WaitlistStatus.ENROLLED);
        assertEquals(WaitlistStatus.ENROLLED, waitlist.getWaitlistStatus());
    }
}
