package ckms;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class KeyRequestTest {
    private KeyRequest keyRequest;

    @BeforeEach
    public void setUp() {
        Developer developer = new Developer("developer1");
        Key key = new Key("key1", new KeyMaterial("keyMaterial1"), ExpirationStatus.ACTIVE, new Vault("vault1"));
        keyRequest = new KeyRequest(developer, key);
    }

    @Test
    public void testGetDeveloper() {
        assertNotNull(keyRequest.getDeveloper());
    }

    @Test
    public void testGetKey() {
        assertNotNull(keyRequest.getKey());
    }

    @Test
    public void testGetSecurityAdministrator() {
        assertNull(keyRequest.getSecurityAdministrator());
    }

    @Test
    public void testSetSecurityAdministrator() {
        SecurityAdministrator securityAdministrator = new SecurityAdministrator("admin1");
        keyRequest.setSecurityAdministrator(securityAdministrator);
        assertEquals(securityAdministrator, keyRequest.getSecurityAdministrator());
    }

    @Test
    public void testMaintainAuditRecord() {
        AuditRecord auditRecord = new AuditRecord("auditRecord1", keyRequest.getKey());
        keyRequest.maintainAuditRecord(auditRecord);
        assertTrue(keyRequest.getAuditRecords().contains(auditRecord));
    }

    @Test
    public void testGenerateComplianceReport() {
        ComplianceReport complianceReport = keyRequest.generateComplianceReport();
        assertNotNull(complianceReport);
    }
}
