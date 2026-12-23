package ucras;

// File: RegistrarTest.java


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
