package ckms;

// File: KeyRequestTest.java


import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class KeyRequestTest {
    private KeyRequest request;

    @BeforeEach
    public void setUp() {
        request = new KeyRequest("1");
    }

    @Test
    public void testAssociate_Success() {
        Key key = request.associate();
        assertNotNull(key);
        assertNull(key.getKeyId());
        assertNull(key.getKeyType());
        assertNull(key.getAlgorithm());
        assertNull(key.getIntendedUse());
        assertNull(key.getRotationSchedule());
        assertNull(key.getExpirationDate());
    }

    @Test
    public void testGenerate_Success() {
        Key key = request.generate();
        assertNotNull(key);
        assertNull(key.getKeyId());
        assertNull(key.getKeyType());
        assertNull(key.getAlgorithm());
        assertNull(key.getIntendedUse());
        assertNull(key.getRotationSchedule());
        assertNull(key.getExpirationDate());
    }
}
