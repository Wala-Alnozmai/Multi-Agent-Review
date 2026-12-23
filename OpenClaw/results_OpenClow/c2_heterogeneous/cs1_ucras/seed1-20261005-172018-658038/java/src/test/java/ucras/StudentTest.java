package ucras;

import org.junit.jupiter.api.*;
import static org.junit.jupiter.api.Assertions.*;

public class StudentTest {
    private Student student;

    @BeforeEach
    public void setUp() {
        student = new Student("12345", "John Doe", "john.doe@example.com");
    }

    @Test
    public void testGetStudentID() {
        assertEquals("12345", student.getStudentID());
    }

    @Test
    public void testSetStudentID() {
        student.setStudentID("54321");
        assertEquals("54321", student.getStudentID());
    }

    @Test
    public void testGetStudentName() {
        assertEquals("John Doe", student.getStudentName());
    }

    @Test
    public void testSetStudentName() {
        student.setStudentName("Jane Doe");
        assertEquals("Jane Doe", student.getStudentName());
    }

    @Test
    public void testGetStudentEmail() {
        assertEquals("john.doe@example.com", student.getStudentEmail());
    }

    @Test
    public void testSetStudentEmail() {
        student.setStudentEmail("jane.doe@example.com");
        assertEquals("jane.doe@example.com", student.getStudentEmail());
    }
}
