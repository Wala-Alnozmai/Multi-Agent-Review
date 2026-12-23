package ckms;

// File: KeyTest.java


import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class KeyTest {

    @Test
    void testConstructor() {
        String keyId = "testKeyId";
        String material = "testMaterial";
        Date expirationDate = new Date();
        Key key = new Key(keyId, material, expirationDate);
        assertEquals(keyId, key.getKeyId());
        assertEquals(material, key.getMaterial());
        assertEquals(expirationDate, key.getExpirationDate());
    }

    @Test
    void testEnroll() {
        Key key = new Key("testKeyId", "testMaterial", new Date());
        Developer dev = new Developer("testDevId", "testIdentity");
        key.enroll(dev);
        // Implement the logic for enrolling in a course
    }

    @Test
    void testGenerate() {
        Key key = new Key("testKeyId", "testMaterial", new Date());
        key.generate();
        // Implement the logic for generating a key
    }

    @Test
    void testGetMaterial() {
        Key key = new Key("testKeyId", "testMaterial", new Date());
        assertEquals("testMaterial", key.getMaterial());
    }

    @Test
    void testGetExpirationDate() {
        Key key = new Key("testKeyId", "testMaterial", new Date());
        assertEquals(new Date(), key.getExpirationDate());
    }

    @Test
    void testGetUsageLog() {
        Key key = new Key("testKeyId", "testMaterial", new Date());
        assertEquals(new ArrayList<>(), key.getUsageLog());
    }

    @Test
    void testGetPendingRequests() {
        Key key = new Key("testKeyId", "testMaterial", new Date());
        assertEquals(new ArrayList<>(), key.getPendingRequests());
    }
}
