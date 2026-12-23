package ckms;

// File: ckms/Credential.java


public class Credential {
    private String credentialId;

    public Credential(String credentialId) {
        this.credentialId = credentialId;
    }

    public String getCredentialId() {
        return credentialId;
    }

    public void setCredentialId(String credentialId) {
        this.credentialId = credentialId;
    }

    public void belongsTo() {
        // Implement belongs to logic
    }
}
