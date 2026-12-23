package ucras;

import org.junit.jupiter.api.*;
import static org.junit.jupiter.api.Assertions.*;

public class CourseTest {
    private Course course;

    @BeforeEach
    public void setUp() {
        List<String> prerequisites = Arrays.asList("CS101", "CS102");
        course = new Course("CS103", "Data Structures", "Dr. Smith", "MWF 10:00 AM", 30, prerequisites);
    }

    @Test
    public void testGetCourseID() {
        assertEquals("CS103", course.getCourseID());
    }

    @Test
    public void testGetCourseName() {
        assertEquals("Data Structures", course.getCourseName());
    }

    @Test
    public void testGetInstructor() {
        assertEquals("Dr. Smith", course.getInstructor());
    }

    @Test
    public void testGetSchedule() {
        assertEquals("MWF 10:00 AM", course.getSchedule());
    }

    @Test
    public void testGetCapacity() {
        assertEquals(30, course.getCapacity());
    }

    @Test
    public void testGetPrerequisites() {
        List<String> expectedPrerequisites = Arrays.asList("CS101", "CS102");
        assertEquals(expectedPrerequisites, course.getPrerequisites());
    }
}
