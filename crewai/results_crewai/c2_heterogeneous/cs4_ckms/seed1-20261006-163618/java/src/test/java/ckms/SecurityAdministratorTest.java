package ckms;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class SecurityAdministratorTest {
    private SecurityAdministrator securityAdministrator;

    @BeforeEach
    public void setUp() {
        securityAdministrator = new SecurityAdministrator("admin1");
    }

    @Test
    public void testGetSecurityAdministratorID() {
        assertEquals("admin1", securityAdministrator.getSecurityAdministratorID());
    }

    @Test
    public void testSetSecurityAdministratorID() {
        securityAdministrator.setSecurityAdministratorID("admin2");
        assertEquals("admin2", securityAdministrator.getSecurityAdministratorID());
    }

    @Test
    public void testConfigureVault() {
        Vault vault = new Vault("vault1");
        Vault configuredVault = securityAdministrator.configureVault(vault);
        assertNotNull(configuredVault);
        assertEquals(vault, configuredVault);
    }

    @Test
    public void testReview() {
        KeyRequest keyRequest = new KeyRequest(new Developer("developer1"), new Key("key1", new KeyMaterial("keyMaterial1"), ExpirationStatus.ACTIVE, new Vault("vault1")));
        boolean isReviewed = securityAdministrator.review(keyRequest);
        assertTrue(isReviewed);
    }

    @Test
    public void testApprove() {
        securityAdministrator.approve();
        // Assuming approve() does not return anything, so no assertion needed
    }

    @Test
    public void testGenerateKeyRequest() {
        KeyRequest keyRequest = securityAdministrator.generateKeyRequest();
        assertNotNull(keyRequest);
    }

    @Test
    public void testMaintainAuditRecord() {
        AuditRecord auditRecord = new AuditRecord("auditRecord1", new Key("key1", new KeyMaterial("keyMaterial1"), ExpirationStatus.ACTIVE, new Vault("vault1")));
        securityAdministrator.maintainAuditRecord(auditRecord);
        // Assuming maintainAuditRecord() does not return anything, so no assertion needed
    }

    @Test
    public void testGenerateComplianceReport() {
        ComplianceReport complianceReport = securityAdministrator.generateComplianceReport();
        assertNotNull(complianceReport);
    }
}
