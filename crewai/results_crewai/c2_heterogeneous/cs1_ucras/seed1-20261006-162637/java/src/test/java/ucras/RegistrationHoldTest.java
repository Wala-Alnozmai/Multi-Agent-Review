package ucras;

import org.junit.jupiter.api.*;
import static org.junit.jupiter.api.Assertions.*;

public class RegistrationHoldTest {
    private RegistrationHold registrationHold;
    private Student student;

    @BeforeEach
    public void setUp() {
        student = new Student("12345", "John Doe", "john.doe@example.com");
        registrationHold = new RegistrationHold("RH12345", "12345", "Financial Aid");
    }

    @Test
    public void testGetRegistrationHoldID() {
        assertEquals("RH12345", registrationHold.getRegistrationHoldID());
    }

    @Test
    public void testGetStudent() {
        assertEquals(student, registrationHold.getStudent());
    }

    @Test
    public void testSetStudent() {
        Student newStudent = new Student("54321", "Jane Doe", "jane.doe@example.com");
        registrationHold.setStudent(newStudent);
        assertEquals(newStudent, registrationHold.getStudent());
    }

    @Test
    public void testGetHoldReason() {
        assertEquals("Financial Aid", registrationHold.getHoldReason());
    }

    @Test
    public void testSetHoldReason() {
        registrationHold.setHoldReason("Health Issues");
        assertEquals("Health Issues", registrationHold.getHoldReason());
    }
}
