package ucras;

// File: StudentTest.java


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
