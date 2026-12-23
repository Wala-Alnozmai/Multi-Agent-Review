package ckms;

// File: VaultTest.java


import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class VaultTest {

    @Test
    void testConstructor() {
        String partition = "testPartition";
        Map<String, String> accessControls = new HashMap<>();
        Vault vault = new Vault(partition, accessControls);
        assertEquals(partition, vault.getPartition());
        assertEquals(accessControls, vault.getAccessControls());
    }

    @Test
    void testStore() {
        Vault vault = new Vault("testPartition", new HashMap<>());
        Key key = new Key("testKeyId", "testMaterial", new Date());
        vault.store(key);
        // Implement the logic for storing a key
    }
}
