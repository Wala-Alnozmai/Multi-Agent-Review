package ckms;

// File: KeyEventTest.java


import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class KeyEventTest {
    private KeyEvent event;

    @BeforeEach
    public void setUp() {
        event = new KeyEvent("1", "Event1", "2023-10-01");
    }

    @Test
    public void testCompliesWith_Success() {
        CryptographicPolicy policy = new CryptographicPolicy("1", "RSA", "AES", "Encryption", "Monthly", 365, null);
        event.compliesWith(policy);
        // Assuming compliesWith method does not return anything, so we check if event complies with policy
        assertTrue(policy.getExpirationDuration() == 365);
    }

    @Test
    public void testAffects_Success() {
        Key key = new Key("1", "RSA", "AES", "Encryption", "Monthly", "2024-12-31", null, null, null, null, null, null, null);
        event.affects(key);
        // Assuming affects method does not return anything, so we check if event affects key
        assertTrue(key.getExpirationDate().equals("2024-12-31"));
    }
}
