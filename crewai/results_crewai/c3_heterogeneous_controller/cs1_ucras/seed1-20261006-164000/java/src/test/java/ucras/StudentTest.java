package ucras;

// File: StudentTest.java


import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class StudentTest {
    private Student student;

    @BeforeEach
    public void setUp() {
        student = new Student("12345", "John Doe", "john.doe@example.com");
    }

    @Test
    public void testRegisterForCourse_Success() {
        Registration registration = student.registerForCourse("CS101");
        assertNotNull(registration);
        assertEquals("CS101", registration.getCourse().getCourseID());
    }

    @Test
    public void testDropFromCourse_Success() {
        Registration registration = student.registerForCourse("CS101");
        student.dropFromCourse("CS101");
        assertNull(student.getEnrollments().stream().filter(r -> r.getCourse().getCourseID().equals("CS101")).findFirst().orElse(null));
    }

    @Test
    public void testApplyHold_Success() {
        student.applyHold("Financial", "Insufficient funds");
        assertNotNull(student.getHolds().stream().filter(h -> h.getHoldType().equals("Financial")).findFirst().orElse(null));
    }
}
