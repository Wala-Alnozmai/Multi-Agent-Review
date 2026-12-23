package ckms;

// File: AuditDataTest.java


import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class AuditDataTest {
    private AuditData data;

    @BeforeEach
    public void setUp() {
        data = new AuditData("1");
    }

    @Test
    public void testRecord_Success() {
        Key key = new Key("1", "RSA", "AES", "Encryption", "Monthly", "2024-12-31", null, null, null, null, null, null, null);
        data.record(key);
        // Assuming record method does not return anything, so we check if key is recorded in audit data
        assertTrue(data.getKey() != null);
    }
}
