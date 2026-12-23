package ckms;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class DeveloperTest {
    private Developer developer;

    @BeforeEach
    public void setUp() {
        developer = new Developer("developer1");
    }

    @Test
    public void testGetDeveloperID() {
        assertEquals("developer1", developer.getDeveloperID());
    }

    @Test
    public void testSetDeveloperID() {
        developer.setDeveloperID("developer2");
        assertEquals("developer2", developer.getDeveloperID());
    }

    @Test
    public void testSubmitKeyRequest() {
        Key key = new Key("key1", new KeyMaterial("keyMaterial1"), ExpirationStatus.ACTIVE, new Vault("vault1"));
        KeyRequest keyRequest = developer.submitKeyRequest(key);
        assertNotNull(keyRequest);
        assertEquals(developer, keyRequest.getDeveloper());
        assertEquals(key, keyRequest.getKey());
    }
}
