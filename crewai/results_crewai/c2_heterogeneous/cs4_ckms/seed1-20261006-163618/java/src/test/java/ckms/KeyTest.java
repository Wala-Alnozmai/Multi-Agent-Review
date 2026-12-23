package ckms;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class KeyTest {
    private Key key;

    @BeforeEach
    public void setUp() {
        Vault vault = new Vault("vault1");
        key = new Key("key1", new KeyMaterial("keyMaterial1"), ExpirationStatus.ACTIVE, vault);
    }

    @Test
    public void testGetKeyID() {
        assertEquals("key1", key.getKeyID());
    }

    @Test
    public void testSetKeyID() {
        key.setKeyID("key2");
        assertEquals("key2", key.getKeyID());
    }

    @Test
    public void testGetKeyMaterial() {
        assertNotNull(key.getKeyMaterial());
    }

    @Test
    public void testSetKeyMaterial() {
        KeyMaterial keyMaterial = new KeyMaterial("keyMaterial2");
        key.setKeyMaterial(keyMaterial);
        assertEquals(keyMaterial, key.getKeyMaterial());
    }

    @Test
    public void testGetExpirationStatus() {
        assertEquals(ExpirationStatus.ACTIVE, key.getExpirationStatus());
    }

    @Test
    public void testSetExpirationStatus() {
        key.setExpirationStatus(ExpirationStatus.EXPIRED);
        assertEquals(ExpirationStatus.EXPIRED, key.getExpirationStatus());
    }

    @Test
    public void testGetVault() {
        assertNotNull(key.getVault());
    }

    @Test
    public void testSetVault() {
        Vault vault = new Vault("vault2");
        key.setVault(vault);
        assertEquals(vault, key.getVault());
    }

    @Test
    public void testAddKeyRequest() {
        KeyRequest keyRequest = new KeyRequest(new Developer("developer1"), key);
        key.addKeyRequest(keyRequest);
        assertTrue(key.getPendingKeyRequests().contains(keyRequest));
    }

    @Test
    public void testRemoveKeyRequest() {
        KeyRequest keyRequest = new KeyRequest(new Developer("developer1"), key);
        key.addKeyRequest(keyRequest);
        key.removeKeyRequest(keyRequest);
        assertFalse(key.getPendingKeyRequests().contains(keyRequest));
    }

    @Test
    public void testConfigure() {
        SecurityAdministrator securityAdministrator = new SecurityAdministrator("admin1");
        key.configure(securityAdministrator);
        // Assuming configure() does not return anything, so no assertion needed
    }

    @Test
    public void testMaintainAuditRecord() {
        AuditRecord auditRecord = new AuditRecord("auditRecord1", key);
        key.maintainAuditRecord(auditRecord);
        assertTrue(key.getAuditRecords().contains(auditRecord));
    }

    @Test
    public void testGenerateComplianceReport() {
        ComplianceReport complianceReport = key.generateComplianceReport();
        assertNotNull(complianceReport);
    }
}
