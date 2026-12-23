package ckms;

// File: Key.java


public class Key {
    private String keyId;
    private String keyMaterial;
    private String status;

    public Key(String keyId, String keyMaterial, String status) {
        this.keyId = keyId;
        this.keyMaterial = keyMaterial;
        this.status = status;
    }

    public String getKeyId() {
        return keyId;
    }

    public String getKeyMaterial() {
        return keyMaterial;
    }

    public String getStatus() {
        return status;
    }

    public void setKeyId(String keyId) {
        this.keyId = keyId;
    }

    public void setKeyMaterial(String keyMaterial) {
        this.keyMaterial = keyMaterial;
    }

    public void setStatus(String status) {
        this.status = status;
    }
}
