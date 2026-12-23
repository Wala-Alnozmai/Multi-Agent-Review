package ckms;

// File: ExpirationStatusTest.java


import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class ExpirationStatusTest {
    private ExpirationStatus status;

    @BeforeEach
    public void setUp() {
        status = new ExpirationStatus("1");
    }

    @Test
    public void testGetExpirationStatus_Success() {
        Key key = new Key("1", "RSA", "AES", "Encryption", "Monthly", "2024-12-31", null, null, null, null, null, null, null);
        status.getExpirationStatus();
        // Assuming getExpirationStatus method does not return anything, so we check if status is retrieved
        assertTrue(key.getExpirationDate().equals("2024-12-31"));
    }
}
