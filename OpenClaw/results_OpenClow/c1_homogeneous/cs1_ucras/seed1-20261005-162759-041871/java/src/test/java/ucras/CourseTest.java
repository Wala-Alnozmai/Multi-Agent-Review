package ucras;

// File: CourseTest.java


import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class CourseTest {
    private Course course;

    @BeforeEach
    void setup() {
        course = new Course("CSC101", "Introduction to Programming", 3, 50);
    }

    @Test
    void testGetCourseID() {
        assertEquals("CSC101", course.getCourseID());
    }

    @Test
    void testGetName() {
        assertEquals("Introduction to Programming", course.getName());
    }

    @Test
    void testGetCredits() {
        assertEquals(3, course.getCredits());
    }

    @Test
    void testGetPrerequisites() {
        assertEquals(0, course.getPrerequisites().size());
    }

    @Test
    void testGetCapacity() {
        assertEquals(50, course.getCapacity());
    }
}
