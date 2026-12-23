package ckms;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class VaultTest {
    private Vault vault;

    @BeforeEach
    public void setUp() {
        vault = new Vault("vault1");
    }

    @Test
    public void testGetVaultID() {
        assertEquals("vault1", vault.getVaultID());
    }

    @Test
    public void testSetVaultID() {
        vault.setVaultID("vault2");
        assertEquals("vault2", vault.getVaultID());
    }

    @Test
    public void testAddKey() {
        Key key = new Key("key1", new KeyMaterial("keyMaterial1"), ExpirationStatus.ACTIVE, vault);
        Key addedKey = vault.addKey(key);
        assertNotNull(addedKey);
        assertTrue(vault.getKeys().contains(addedKey));
    }

    @Test
    public void testRemoveKey() {
        Key key = new Key("key1", new KeyMaterial("keyMaterial1"), ExpirationStatus.ACTIVE, vault);
        vault.addKey(key);
        vault.removeKey(key);
        assertFalse(vault.getKeys().contains(key));
    }

    @Test
    public void testConfigure() {
        SecurityAdministrator securityAdministrator = new SecurityAdministrator("admin1");
        vault.configure(securityAdministrator);
        // Assuming configure() does not return anything, so no assertion needed
    }
}
