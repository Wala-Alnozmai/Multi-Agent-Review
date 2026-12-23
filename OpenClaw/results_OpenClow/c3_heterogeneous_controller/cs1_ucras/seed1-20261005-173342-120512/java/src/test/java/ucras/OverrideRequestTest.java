package ucras;

// File: OverrideRequestTest.java


import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class OverrideRequestTest {
    private OverrideRequest overrideRequest;

    @BeforeEach
    public void setUp() {
        overrideRequest = new OverrideRequest(new Student("12345", "John Doe", "john.doe@example.com"), new Course("CS101", "Introduction to Computer Science"), true);
    }

    @Test
    public void testGetStudent_Success() {
        assertEquals("12345", overrideRequest.getStudent().getStudentId());
    }

    @Test
    public void testGetCourse_Success() {
        assertEquals("CS101", overrideRequest.getCourse().getCourseID());
    }

    @Test
    public void testGetAdvisorDecision_Success() {
        assertTrue(overrideRequest.getAdvisorDecision());
    }
}
