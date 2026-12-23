package ckms;

// File: VaultTest.java


import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class VaultTest {
    private Vault vault;

    @BeforeEach
    public void setUp() {
        vault = new Vault("1", "Production");
    }

    @Test
    public void testAssign_Success() {
        Key key = new Key("1", "RSA", "AES", "Encryption", "Monthly", "2024-12-31", null, null, null, null, null, null, null);
        vault.assign(key);
        // Assuming assign method does not return anything, so we check if key is added to vault
        assertTrue(vault.getKeys().contains(key));
    }
}
