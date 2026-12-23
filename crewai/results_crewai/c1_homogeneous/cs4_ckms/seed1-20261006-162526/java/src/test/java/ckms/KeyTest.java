package ckms;

// File: KeyTest.java


import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class KeyTest {
    private Key key;

    @BeforeEach
    void setUp() {
        key = new Key("testKeyId", "testKeyMaterial", "testStatus");
    }

    @Test
    void testGetKeyId() {
        assertEquals("testKeyId", key.getKeyId());
    }

    @Test
    void testGetKeyMaterial() {
        assertEquals("testKeyMaterial", key.getKeyMaterial());
    }

    @Test
    void testGetStatus() {
        assertEquals("testStatus", key.getStatus());
    }

    @Test
    void testSetKeyId() {
        key.setKeyId("newKeyId");
        assertEquals("newKeyId", key.getKeyId());
    }

    @Test
    void testSetKeyMaterial() {
        key.setKeyMaterial("newKeyMaterial");
        assertEquals("newKeyMaterial", key.getKeyMaterial());
    }

    @Test
    void testSetStatus() {
        key.setStatus("newStatus");
        assertEquals("newStatus", key.getStatus());
    }
}
