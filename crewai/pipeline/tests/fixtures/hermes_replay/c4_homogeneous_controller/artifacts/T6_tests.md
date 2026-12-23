Here is the complete corrected artifact:

```java
// File: ucras/StudentTest.java
package ucras;

import org.junit.jupiter.api.*;
import static org.junit.jupiter.api.Assertions.*;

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

public class AdvisorTest {

    @BeforeEach
    void setUp() {
        // No setup required
    }

    @Test
    void testAdvisorConstructor() {
        String advisorID = "AdvisorID";
        Advisor advisor = new Advisor(advisorID);
        assertEquals(advisorID, advisor.getAdvisorID());
        assertEquals("", advisor.getAdviseeID());
    }

    @Test
    void testAdvisee() {
        Advisor advisor = new Advisor("AdvisorID");
        Student student = new Student("StudentID", "CourseID");
        assertTrue(advisor.advisee(student));
    }

    @Test
    void testGetAdvisee() {
        Advisor advisor = new Advisor("AdvisorID");
        assertEquals(new Student("StudentID"), advisor.getAdvisee());
    }
}

// File: ucras/RegistrarTest.java
package ucras;

import org.junit.jupiter.api.*;
import static org.junit.jupiter.api.Assertions.*;

public class RegistrarTest {

    @BeforeEach
    void setUp() {
        // No setup required
    }

    @Test
    void testRegistrarConstructor() {
        String registrarID = "RegistrarID";
        Registrar registrar = new Registrar(registrarID);
        assertEquals(registrarID, registrar.getRegistrarID());
    }

    @Test
    void testManageCourse() {
        Registrar registrar = new Registrar("RegistrarID");
        Course course = new Course("CourseID", "Instructor", new Date(), 1);
        assertTrue(registrar.manageCourse(course));
    }

    @Test
    void testGetCourses() {
        Registrar registrar = new Registrar("RegistrarID");
        assertEquals(List.of(new Course("CourseID")), registrar.getCourses());
    }
}
```