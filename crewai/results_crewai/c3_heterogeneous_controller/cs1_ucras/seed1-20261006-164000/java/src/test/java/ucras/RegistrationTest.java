package ucras;

// File: RegistrationTest.java


import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class RegistrationTest {
    private Student student;
    private Course course;
    private Registration registration;

    @BeforeEach
    public void setUp() {
        student = new Student("12345", "John Doe", "john.doe@example.com");
        course = new Course("CS101", "Introduction to Computer Science");
        registration = new Registration(student, course, true);
    }

    @Test
    public void testSubmitOverrideRequest_Success() {
        OverrideRequest overrideRequest = registration.submitOverrideRequest(true);
        assertNotNull(overrideRequest);
        assertTrue(overrideRequest.hasOverrideRequest());
    }

    @Test
    public void testSetEnrollmentStatus_Success() {
        registration.setEnrollmentStatus(false);
        assertFalse(registration.getEnrollmentStatus());
    }
}
