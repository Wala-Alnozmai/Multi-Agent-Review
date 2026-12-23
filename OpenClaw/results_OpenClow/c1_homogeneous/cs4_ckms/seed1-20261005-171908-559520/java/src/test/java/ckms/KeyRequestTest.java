package ckms;

// File: KeyRequestTest.java


import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class KeyRequestTest {

    @Test
    void testConstructor() {
        String keyRequestId = "testRequestId";
        String status = "testStatus";
        KeyRequest keyRequest = new KeyRequest(keyRequestId, status);
        assertEquals(keyRequestId, keyRequest.getKeyRequestId());
        assertEquals(status, keyRequest.getStatus());
    }

    @Test
    void testRequestKey() {
        KeyRequest keyRequest = new KeyRequest("testRequestId", "testStatus");
        Developer dev = new Developer("testDevId", "testIdentity");
        keyRequest.requestKey(dev);
        // Implement the logic for requesting a key
    }

    @Test
    void testGetStatusLabel() {
        KeyRequest keyRequest = new KeyRequest("testRequestId", "testStatus");
        assertEquals("testStatus", keyRequest.getStatusLabel());
    }
}
