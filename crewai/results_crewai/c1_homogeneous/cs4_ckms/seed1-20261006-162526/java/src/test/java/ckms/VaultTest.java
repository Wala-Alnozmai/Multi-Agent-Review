package ckms;

// File: VaultTest.java


import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class VaultTest {
    private Vault vault;

    @BeforeEach
    void setUp() {
        vault = new Vault();
    }

    @Test
    void testStoresKey() {
        Key key = new Key("testKeyId", "testKeyMaterial", "testStatus");
        vault.stores(key);
        assertEquals(1, vault.getKeys().size());
    }

    @Test
    void testGetKeys() {
        assertEquals(0, vault.getKeys().size());
    }
}
