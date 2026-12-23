package ckms;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class AuditRecordTest {
    private AuditRecord auditRecord;

    @BeforeEach
    public void setUp() {
        Key key = new Key("key1", new KeyMaterial("keyMaterial1"), ExpirationStatus.ACTIVE, new Vault("vault1"));
        auditRecord = new AuditRecord("auditRecord1", key);
    }

    @Test
    public void testGetAuditRecordID() {
        assertEquals("auditRecord1", auditRecord.getAuditRecordID());
    }

    @Test
    public void testSetAuditRecordID() {
        auditRecord.setAuditRecordID("auditRecord2");
        assertEquals("auditRecord2", auditRecord.getAuditRecordID());
    }

    @Test
    public void testGetKey() {
        assertNotNull(auditRecord.getKey());
    }
}
