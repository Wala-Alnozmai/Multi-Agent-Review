package ckms;

import java.util.ArrayList;
import java.util.List;

public class KeyRequest {
    private Developer developer;
    private Key key;
    private SecurityAdministrator securityAdministrator;
    private List<AuditRecord> auditRecords;

    public KeyRequest(Developer developer, Key key) {
        this.developer = developer;
        this.key = key;
        this.auditRecords = new ArrayList<>();
    }

    // Getters and setters
    // Submit, approve, generate key request, request key, maintain audit record, generate compliance report
}
