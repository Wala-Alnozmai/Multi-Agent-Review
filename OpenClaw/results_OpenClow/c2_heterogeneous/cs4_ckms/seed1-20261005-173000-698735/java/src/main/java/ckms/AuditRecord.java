package ckms;

public class AuditRecord {
    private String auditRecordID;
    private Key key;

    public AuditRecord(String auditRecordID, Key key) {
        this.auditRecordID = auditRecordID;
        this.key = key;
    }

    public String getAuditRecordID() {
        return auditRecordID;
    }

    public void setAuditRecordID(String auditRecordID) {
        this.auditRecordID = auditRecordID;
    }

    public Key getKey() {
        return key;
    }

    public void setKey(Key key) {
        this.key = key;
    }
}
