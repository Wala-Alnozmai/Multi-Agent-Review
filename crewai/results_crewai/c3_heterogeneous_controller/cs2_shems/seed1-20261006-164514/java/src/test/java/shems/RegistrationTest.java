package shems;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class RegistrationTest {
    private Registration registration;

    @BeforeEach
    public void setUp() {
        registration = new Registration("Course123", "2023-10-01", "2023-12-31");
    }

    @Test
    public void testGetCourseId() {
        assertEquals("Course123", registration.getCourseId());
    }

    @Test
    public void testGetStartDate() {
        assertEquals("2023-10-01", registration.getStartDate());
    }

    @Test
    public void testGetEndDate() {
        assertEquals("2023-12-31", registration.getEndDate());
    }
}
