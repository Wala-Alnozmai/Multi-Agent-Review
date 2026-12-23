package ucras;

import org.junit.jupiter.api.*;
import static org.junit.jupiter.api.Assertions.*;

public class EnrollmentTest {
    private Enrollment enrollment;
    private Student student;
    private Course course;

    @BeforeEach
    public void setUp() {
        student = new Student("12345", "John Doe", "john.doe@example.com");
        course = new Course("CS103", "Data Structures", "Dr. Smith", "MWF 10:00 AM", 30, Arrays.asList("CS101", "CS102"));
        enrollment = new Enrollment("E12345", "12345", "CS103", "Fall2023", EnrollmentStatus.ENROLLED);
    }

    @Test
    public void testGetEnrollmentID() {
        assertEquals("E12345", enrollment.getEnrollmentID());
    }

    @Test
    public void testGetStudent() {
        assertEquals(student, enrollment.getStudent());
    }

    @Test
    public void testSetStudent() {
        Student newStudent = new Student("54321", "Jane Doe", "jane.doe@example.com");
        enrollment.setStudent(newStudent);
        assertEquals(newStudent, enrollment.getStudent());
    }

    @Test
    public void testGetCourse() {
        assertEquals(course, enrollment.getCourse());
    }

    @Test
    public void testSetCourse() {
        Course newCourse = new Course("CS104", "Algorithms", "Dr. Johnson", "TTh 10:00 AM", 25, Arrays.asList("CS103"));
        enrollment.setCourse(newCourse);
        assertEquals(newCourse, enrollment.getCourse());
    }

    @Test
    public void testGetTermCalendar() {
        assertNotNull(enrollment.getTermCalendar());
    }

    @Test
    public void testSetTermCalendar() {
        TermCalendar newTermCalendar = new TermCalendar("Spring2024");
        enrollment.setTermCalendar(newTermCalendar);
        assertEquals(newTermCalendar, enrollment.getTermCalendar());
    }

    @Test
    public void testGetEnrollmentStatus() {
        assertEquals(EnrollmentStatus.ENROLLED, enrollment.getEnrollmentStatus());
    }

    @Test
    public void testSetEnrollmentStatus() {
        enrollment.setEnrollmentStatus(EnrollmentStatus.WAITLISTED);
        assertEquals(EnrollmentStatus.WAITLISTED, enrollment.getEnrollmentStatus());
    }
}
