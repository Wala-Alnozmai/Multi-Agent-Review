package ucras;

import org.junit.jupiter.api.*;

public class StudentTest {

    @BeforeEach
    void setUp() {
        // No setup required
    }

    @Test
    void testStudentConstructor() {
        String studentID = "StudentID";
        String courseID = "CourseID";
        Student student = new Student(studentID, courseID);
        assertEquals(studentID, student.getStudentID());
        assertEquals(courseID, student.getCourseID());
    }

    @Test
    void testRegisterForCourse_Success() {
        String courseID = "CourseID";
        Student student = new Student("StudentID", courseID);
        assertTrue(student.registerForCourse(courseID));
    }

    @Test
    void testGetCourseSchedule() {
        String courseID = "CourseID";
        Student student = new Student("StudentID", courseID);
        assertEquals(new Date(), student.getCourseSchedule(courseID));
    }

    @Test
    void testIsCourseFull() {
        String courseID = "CourseID";
        Student student = new Student("StudentID", courseID);
        assertTrue(student.isCourseFull(courseID));
    }

    @Test
    void testGetAdvisor() {
        Student student = new Student("StudentID", "CourseID");
        assertEquals(new Advisor("AdvisorID"), student.getAdvisor());
    }

    @Test
    void testGetCoursePrerequisites() {
        String courseID = "CourseID";
        Student student = new Student("StudentID", courseID);
        assertEquals(List.of(new Course("CourseID")), student.getCoursePrerequisites(courseID));
    }
}

// File: ucras/CourseTest.java
package ucras;

import org.junit.jupiter.api.*;
import static org.junit.jupiter.api.Assertions.*;
