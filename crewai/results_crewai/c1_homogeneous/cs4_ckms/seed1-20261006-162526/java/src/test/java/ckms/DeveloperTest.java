package ckms;

// File: DeveloperTest.java


import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class DeveloperTest {
    private Developer developer;

    @BeforeEach
    void setUp() {
        developer = new Developer("testAccount", "testKeyRequestId");
    }

    @Test
    void testRegisterForCourse_Success() {
        assertTrue(developer.registerForCourse("testCourseID"));
    }

    @Test
    void testRegisterForCourse_Failure() {
        // Test failure scenario
        assertFalse(developer.registerForCourse(null));
    }

    @Test
    void testGetAccount() {
        assertEquals("testAccount", developer.getAccount());
    }

    @Test
    void testGetKeyRequestId() {
        assertEquals("testKeyRequestId", developer.getKeyRequestId());
    }

    @Test
    void testSetAccount() {
        developer.setAccount("newAccount");
        assertEquals("newAccount", developer.getAccount());
    }

    @Test
    void testSetKeyRequestId() {
        developer.setKeyRequestId("newKeyRequestId");
        assertEquals("newKeyRequestId", developer.getKeyRequestId());
    }
}
