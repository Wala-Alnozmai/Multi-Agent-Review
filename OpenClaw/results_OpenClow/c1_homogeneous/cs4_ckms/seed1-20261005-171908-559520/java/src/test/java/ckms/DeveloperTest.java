package ckms;

// File: DeveloperTest.java


import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class DeveloperTest {

    @Test
    void testConstructor() {
        String developerId = "testDevId";
        String identity = "testIdentity";
        Developer dev = new Developer(developerId, identity);
        assertEquals(developerId, dev.getDeveloperId());
        assertEquals(identity, dev.getIdentity());
    }

    @Test
    void testEnrollIn() {
        Developer dev = new Developer("testDevId", "testIdentity");
        Key key = new Key("testKeyId", "testMaterial", new Date());
        dev.enrollIn(key);
        // Implement the logic for enrolling in a course
    }
}
