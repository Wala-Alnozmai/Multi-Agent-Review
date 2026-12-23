package shems;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class ResidentServiceTest {
    private ResidentService residentService;

    @BeforeEach
    public void setUp() {
        residentService = new ResidentService();
    }

    @Test
    public void testRegisterForCourse_Success() {
        Resident resident = new Resident("123", "John Doe", "john.doe@example.com", "password123");
        Course course = new Course("Course123", "Introduction to Java", "2023-10-01", "2023-12-31");
        assertTrue(residentService.registerForCourse(resident, course));
    }

    @Test
    public void testRegisterForCourse_Failure() {
        Resident resident = new Resident("123", "John Doe", "john.doe@example.com", "password123");
        Course course = new Course("Course123", "Introduction to Java", "2023-10-01", "2023-12-31");
        residentService.registerForCourse(resident, course);
        assertFalse(residentService.registerForCourse(resident, course));
    }
}
