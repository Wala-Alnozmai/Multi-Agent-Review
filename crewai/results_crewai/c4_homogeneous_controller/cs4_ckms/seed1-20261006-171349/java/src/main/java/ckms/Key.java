package ckms;

// File: ckms/Key.java


public class Key {
    private String keyId;
    private String status;

    public Key(String keyId, String status) {
        this.keyId = keyId;
        this.status = status;
    }

    public String getKeyId() {
        return keyId;
    }

    public void setKeyId(String keyId) {
        this.keyId = keyId;
    }

    public String getStatus() {
        return status;
    }

    public void setStatus(String status) {
        this.status = status;
    }

    public void issueCredential() {
        // Implement credential issuance logic
    }

    public void storeKey() {
        // Implement key storage logic
    }
}
