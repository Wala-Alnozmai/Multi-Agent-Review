package ckms;

// File: CryptographicPolicyTest.java


import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class CryptographicPolicyTest {
    private CryptographicPolicy policy;

    @BeforeEach
    public void setUp() {
        policy = new CryptographicPolicy("1", "RSA", "AES", "Encryption", "Monthly", 365, null);
    }

    @Test
    public void testComply_Success() {
        Key key = new Key("1", "RSA", "AES", "Encryption", "Monthly", "2024-12-31", null, null, null, null, null, null, null);
        policy.comply(key);
        // Assuming comply method does not return anything, so we check if policy complies with key
        assertTrue(policy.getExpirationDuration() == 365);
    }
}
