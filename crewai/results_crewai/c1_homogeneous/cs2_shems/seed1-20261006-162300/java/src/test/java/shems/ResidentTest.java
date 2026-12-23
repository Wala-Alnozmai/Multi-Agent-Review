package shems;

// File: ResidentTest.java


import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class ResidentTest {

    @Test
    void testConstructor() {
        Resident resident = new Resident("123456", "John Doe");
        assertEquals("123456", resident.getStudentID());
        assertEquals("John Doe", resident.getName());
    }

    @Test
    void testRegisterForCourse() {
        Resident resident = new Resident("123456", "John Doe");
        assertTrue(resident.registerForCourse("CSE101"));
    }

    @Test
    void testGetStudentID() {
        Resident resident = new Resident("123456", "John Doe");
        assertEquals("123456", resident.getStudentID());
    }

    @Test
    void testGetName() {
        Resident resident = new Resident("123456", "John Doe");
        assertEquals("John Doe", resident.getName());
    }

    @Test
    void testGetPreferences() {
        Resident resident = new Resident("123456", "John Doe");
        assertNull(resident.getPreferences());
    }

    @Test
    void testIsOverrideAutomaticSchedule() {
        Resident resident = new Resident("123456", "John Doe");
        assertFalse(resident.isOverrideAutomaticSchedule());
    }

    @Test
    void testSetOverrideAutomaticSchedule() {
        Resident resident = new Resident("123456", "John Doe");
        resident.setOverrideAutomaticSchedule(true);
        assertTrue(resident.isOverrideAutomaticSchedule());
    }
}
