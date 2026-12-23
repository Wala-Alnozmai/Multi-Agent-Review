```java
// File: StudentTest.java
package ucras;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class StudentTest {
    private Student student;

    @BeforeEach
    void setup() {
        student = new Student("123456", "John Doe", "Computer Science");
    }

    @Test
    void testGetStudentID() {
        assertEquals("123456", student.getStudentID());
    }

    @Test
    void testGetName() {
        assertEquals("John Doe", student.getName());
    }

    @Test
    void testGetMajor() {
        assertEquals("Computer Science", student.getMajor());
    }

    @Test
    void testRegisterForCourse_Success() {
        // Implement registration logic here
        assertTrue(student.registerForCourse("CSC101"));
    }

    @Test
    void testDropCourse() {
        // Implement drop course logic here
        assertTrue(student.dropCourse("CSC101"));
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

// File: AdvisorTest.java
package ucras;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class AdvisorTest {
    private Advisor advisor;

    @BeforeEach
    void setup() {
        advisor = new Advisor("A101", "John Smith");
    }

    @Test
    void testGetAdvisorID() {
        assertEquals("A101", advisor.getAdvisorID());
    }

    @Test
    void testGetName() {
        assertEquals("John Smith", advisor.getName());
    }
}

// File: RegistrarTest.java
package ucras;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class RegistrarTest {
    private Registrar registrar;

    @BeforeEach
    void setup() {
        registrar = new Registrar("R101", "Jane Doe");
    }

    @Test
    void testManageCourse() {
        // Implement course management logic here
        assertTrue(registrar.manageCourse(new Course("CSC101", "Introduction to Programming", 3, 50)));
    }

    @Test
    void testRegisterStudent() {
        // Implement registration logic here
        assertTrue(registrar.registerStudent(new Student("123456", "John Doe", "Computer Science")));
    }

    @Test
    void testDropStudent() {
        // Implement drop student logic here
        assertTrue(registrar.dropStudent(new Student("123456", "John Doe", "Computer Science")));
    }

    @Test
    void testIsCourseAvailable() {
        // Implement availability logic here
        assertTrue(registrar.isCourseAvailable(new Course("CSC101", "Introduction to Programming", 3, 50)));
    }

    @Test
    void testAddPrerequisite() {
        // Implement prerequisite addition logic here
        assertTrue(registrar.addPrerequisite(new Course("CSC101", "Introduction to Programming", 3, 50), new Course("CSC102", "Data Structures", 3, 50)));
    }
}
```