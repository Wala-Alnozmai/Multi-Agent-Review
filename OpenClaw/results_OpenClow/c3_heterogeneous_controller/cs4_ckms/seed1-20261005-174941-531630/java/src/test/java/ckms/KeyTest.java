package ckms;

// File: KeyTest.java


import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class KeyTest {
    private Key key;

    @BeforeEach
    public void setUp() {
        key = new Key("1", "RSA", "AES", "Encryption", "Monthly", "2024-12-31", null, null, null, null, null, null, null);
    }

    @Test
    public void testAssociate_Success() {
        KeyRequest request = new KeyRequest("1");
        Key associatedKey = key.associate(request);
        assertNotNull(associatedKey);
        assertNull(associatedKey.getKeyId());
        assertNull(associatedKey.getKeyType());
        assertNull(associatedKey.getAlgorithm());
        assertNull(associatedKey.getIntendedUse());
        assertNull(associatedKey.getRotationSchedule());
        assertNull(associatedKey.getExpirationDate());
    }

    @Test
    public void testAssign_Success() {
        Vault vault = key.assign("1");
        assertNotNull(vault);
        assertEquals("1", vault.getVaultId());
        assertNull(vault.getEnvironment());
    }

    @Test
    public void testEncrypt_Success() {
        KeyMaterial material = new KeyMaterial("1", "material");
        KeyMaterial encryptedMaterial = key.encrypt("1");
        assertNotNull(encryptedMaterial);
        assertEquals("1", encryptedMaterial.getKeyMaterialId());
        assertNull(encryptedMaterial.getKeyMaterial());
    }

    @Test
    public void testComply_Success() {
        CryptographicPolicy policy = new CryptographicPolicy("1", "RSA", "AES", "Encryption", "Monthly", 365, null);
        CryptographicPolicy compliantPolicy = key.comply();
        assertNotNull(compliantPolicy);
        assertEquals("1", compliantPolicy.getPolicyId());
        assertEquals("RSA", compliantPolicy.getKeyType());
        assertEquals("AES", compliantPolicy.getAlgorithm());
        assertEquals("Encryption", compliantPolicy.getIntendedUse());
        assertEquals("Monthly", compliantPolicy.getRotationSchedule());
        assertEquals(365, compliantPolicy.getExpirationDuration());
    }

    @Test
    public void testInclude_Success() {
        ComplianceReport report = key.include();
        assertNotNull(report);
        assertNull(report.getReportId());
        assertNull(report.getKey());
    }

    @Test
    public void testRecord_Success() {
        AuditData data = key.record();
        assertNotNull(data);
        assertNull(data.getDataId());
        assertNull(data.getKey());
    }

    @Test
    public void testPrepareForExport_Success() {
        AuditLogExport export = key.prepareForExport();
        assertNotNull(export);
        assertNull(export.getExportId());
        assertNull(export.getKeys());
    }

    @Test
    public void testGenerate_Success() {
        KeyEvent event = key.generate();
        assertNotNull(event);
        assertNull(event.getEventId());
        assertNull(event.getEventType());
        assertNull(event.getTimestamp());
    }

    @Test
    public void testAffect_Success() {
        KeyEvent event = key.affect();
        assertNotNull(event);
        assertNull(event.getEventId());
        assertNull(event.getEventType());
        assertNull(event.getTimestamp());
    }

    @Test
    public void testGetExpirationStatus_Success() {
        ExpirationStatus status = key.getExpirationStatus();
        assertNotNull(status);
        assertNull(status.getStatusId());
        assertNull(status.getKey());
    }
}
