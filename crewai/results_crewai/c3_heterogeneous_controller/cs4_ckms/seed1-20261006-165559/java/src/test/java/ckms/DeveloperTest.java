package ckms;

// File: DeveloperTest.java


import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class DeveloperTest {
    private Developer developer;

    @BeforeEach
    public void setUp() {
        developer = new Developer("1", "John Doe", "john.doe@example.com");
    }

    @Test
    public void testDevelop_Success() {
        Key key = developer.develop("RSA", "AES", "Encryption", "Monthly", "2024-12-31");
        assertNotNull(key);
        assertEquals("RSA", key.getKeyType());
        assertEquals("AES", key.getAlgorithm());
        assertEquals("Encryption", key.getIntendedUse());
        assertEquals("Monthly", key.getRotationSchedule());
        assertEquals("2024-12-31", key.getExpirationDate());
    }

    @Test
    public void testDevelop_NullParameters() {
        Key key = developer.develop(null, null, null, null, null);
        assertNotNull(key);
        assertNull(key.getKeyType());
        assertNull(key.getAlgorithm());
        assertNull(key.getIntendedUse());
        assertNull(key.getRotationSchedule());
        assertNull(key.getExpirationDate());
    }
}
