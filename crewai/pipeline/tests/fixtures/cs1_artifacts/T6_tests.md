// File: StudentTest.java
package ucras;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class StudentTest {

    private Student student;

    @BeforeEach
    void setUp() {
        student = new Student("123456", "John Doe", "johndoe@example.com");
    }

    @Test
    void testGetStudentID() {
        assertEquals("123456", student.getStudentID());
    }

    @Test
    void testSetStudentID() {
        student.setStudentID("789012");
        assertEquals("789012", student.getStudentID());
    }

    @Test
    void testGetName() {
        assertEquals("John Doe", student.getName());
    }

    @Test
    void testSetName() {
        student.setName("Jane Doe");
        assertEquals("Jane Doe", student.getName());
    }

    @Test
    void testGetEmail() {
        assertEquals("johndoe@example.com", student.getEmail());
    }

    @Test
    void testSetEmail() {
        student.setEmail("janedoe@example.com");
        assertEquals("janedoe@example.com", student.getEmail());
    }

    @Test
    void testRegisterForCourse_Success() {
        assertTrue(student.registerForCourse("CSC101"));
    }

    @Test
    void testRegisterForCourse_Failure() {
        // Test registration failure (e.g., course does not exist)
        assertFalse(student.registerForCourse("NONEXISTENTCOURSE"));
    }

    @Test
    void testDropCourse() {
        // Test dropping a course
        student.dropCourse("CSC101");
    }

    @Test
    void testEnrollInCourse() {
        // Test enrolling in a course
        student.enrollInCourse("CSC101");
    }
}

// File: CourseTest.java
package ucras;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class CourseTest {

    private Course course;

    @BeforeEach
    void setUp() {
        course = new Course("CSC101", "Introduction to Programming", "John Smith", "Computer Science", 50, List.of("MATH101"));
    }

    @Test
    void testGetCourseID() {
        assertEquals("CSC101", course.getCourseID());
    }

    @Test
    void testSetCourseID() {
        course.setCourseID("CSC102");
        assertEquals("CSC102", course.getCourseID());
    }

    @Test
    void testGetName() {
        assertEquals("Introduction to Programming", course.getName());
    }

    @Test
    void testSetName() {
        course.setName("Introduction to Data Structures");
        assertEquals("Introduction to Data Structures", course.getName());
    }

    @Test
    void testGetInstructor() {
        assertEquals("John Smith", course.getInstructor());
    }

    @Test
    void testSetInstructor() {
        course.setInstructor("Jane Doe");
        assertEquals("Jane Doe", course.getInstructor());
    }

    @Test
    void testGetDepartment() {
        assertEquals("Computer Science", course.getDepartment());
    }

    @Test
    void testSetDepartment() {
        course.setDepartment("Mathematics");
        assertEquals("Mathematics", course.getDepartment());
    }

    @Test
    void testGetCapacity() {
        assertEquals(50, course.getCapacity());
    }

    @Test
    void testSetCapacity() {
        course.setCapacity(100);
        assertEquals(100, course.getCapacity());
    }

    @Test
    void testGetPrerequisites() {
        assertEquals(List.of("MATH101"), course.getPrerequisites());
    }

    @Test
    void testSetPrerequisites() {
        course.setPrerequisites(List.of("CSC102", "STAT101"));
        assertEquals(List.of("CSC102", "STAT101"), course.getPrerequisites());
    }

    @Test
    void testRegisterForCourse() {
        // Test registration logic
        assertTrue(course.registerForCourse(new Student("123456", "John Doe", "johndoe@example.com")));
    }

    @Test
    void testDropCourse() {
        // Test dropping a course
        course.dropCourse(new Student("123456", "John Doe", "johndoe@example.com"));
    }

    @Test
    void testEnrollInCourse() {
        // Test enrolling in a course
        course.enrollInCourse(new Student("123456", "John Doe", "johndoe@example.com"));
    }
}