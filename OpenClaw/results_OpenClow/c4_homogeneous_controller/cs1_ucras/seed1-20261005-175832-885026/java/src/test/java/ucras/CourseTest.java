package ucras;

import org.junit.jupiter.api.*;

public class CourseTest {

    @BeforeEach
    void setUp() {
        // No setup required
    }

    @Test
    void testCourseConstructor() {
        String courseID = "CourseID";
        String instructor = "Instructor";
        Date schedule = new Date();
        int capacity = 1;
        Course course = new Course(courseID, instructor, schedule, capacity);
        assertEquals(courseID, course.getCourseID());
        assertEquals(instructor, course.getInstructor());
        assertEquals(schedule, course.getSchedule());
        assertEquals(capacity, course.getCapacity());
    }

    @Test
    void testEnrollStudent() {
        String courseID = "CourseID";
        Course course = new Course(courseID, "Instructor", new Date(), 1);
        Student student = new Student("StudentID", courseID);
        assertTrue(course.enrollStudent(student));
    }

    @Test
    void testIsFull() {
        String courseID = "CourseID";
        Course course = new Course(courseID, "Instructor", new Date(), 1);
        assertTrue(course.isFull());
    }

    @Test
    void testGetCoursePrerequisites() {
        String courseID = "CourseID";
        Course course = new Course(courseID, "Instructor", new Date(), 1);
        assertEquals(List.of(new Course("CourseID")), course.getCoursePrerequisites(courseID));
    }
}

// File: ucras/AdvisorTest.java
package ucras;

import org.junit.jupiter.api.*;
import static org.junit.jupiter.api.Assertions.*;
