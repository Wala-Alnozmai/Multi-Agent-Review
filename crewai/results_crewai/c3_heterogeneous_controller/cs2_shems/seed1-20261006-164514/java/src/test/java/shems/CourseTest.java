package shems;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class CourseTest {
    private Course course;

    @BeforeEach
    public void setUp() {
        course = new Course("Course123", "Introduction to Java", "2023-10-01", "2023-12-31");
    }

    @Test
    public void testGetCourseId() {
        assertEquals("Course123", course.getCourseId());
    }

    @Test
    public void testGetTitle() {
        assertEquals("Introduction to Java", course.getTitle());
    }

    @Test
    public void testGetStartDate() {
        assertEquals("2023-10-01", course.getStartDate());
    }

    @Test
    public void testGetEndDate() {
        assertEquals("2023-12-31", course.getEndDate());
    }
}
