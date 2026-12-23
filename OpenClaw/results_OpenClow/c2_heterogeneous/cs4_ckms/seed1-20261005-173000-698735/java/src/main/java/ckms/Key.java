package ckms;

import java.util.ArrayList;
import java.util.List;

public class Key {
    private String keyID;
    private KeyMaterial keyMaterial;
    private ExpirationStatus expirationStatus;
    private Vault vault;
    private VaultAccessToken vaultAccessToken;
    private List<KeyRequest> pendingKeyRequests;
    private List<AuditRecord> auditRecords;
    private List<ComplianceReport> complianceReports;

    public Key(String keyID, KeyMaterial keyMaterial, ExpirationStatus expirationStatus, Vault vault) {
        this.keyID = keyID;
        this.keyMaterial = keyMaterial;
        this.expirationStatus = expirationStatus;
        this.vault = vault;
        this.pendingKeyRequests = new ArrayList<>();
        this.auditRecords = new ArrayList<>();
        this.complianceReports = new ArrayList<>();
    }

    // Getters and setters
    // Key operations (encrypt, decrypt, sign, verify etc.)
}
