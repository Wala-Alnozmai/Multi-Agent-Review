package ckms;

// File: KeyRequestTest.java


import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class KeyRequestTest {
    private KeyRequest keyRequest;

    @BeforeEach
    void setUp() {
        keyRequest = new KeyRequest("testRequestId", "testStatus");
    }

    @Test
    void testGetRequestId() {
        assertEquals("testRequestId", keyRequest.getRequestId());
    }

    @Test
    void testGetStatus() {
        assertEquals("testStatus", keyRequest.getStatus());
    }

    @Test
    void testSetRequestId() {
        keyRequest.setRequestId("newRequestId");
        assertEquals("newRequestId", keyRequest.getRequestId());
    }

    @Test
    void testSetStatus() {
        keyRequest.setStatus("newStatus");
        assertEquals("newStatus", keyRequest.getStatus());
    }
}
