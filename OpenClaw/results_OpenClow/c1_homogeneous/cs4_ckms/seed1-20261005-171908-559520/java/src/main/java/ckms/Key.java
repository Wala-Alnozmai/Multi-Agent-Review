package ckms;

// File: Key.java


import java.util.Date;
import java.util.List;

public class Key {
    private String keyId;
    private String material;
    private Date expirationDate;
    private List<String> usageLog;
    private List<KeyRequest> pendingRequests;

    public Key(String keyId, String material, Date expirationDate) {
        this.keyId = keyId;
        this.material = material;
        this.expirationDate = expirationDate;
        this.usageLog = new ArrayList<>();
        this.pendingRequests = new ArrayList<>();
    }

    public void enroll(Developer dev) {
        // Implement the logic for enrolling in a course
    }

    public void generate() {
        // Implement the logic for generating a key
    }

    public String getMaterial() {
        return material;
    }

    public Date getExpirationDate() {
        return expirationDate;
    }

    public List<String> getUsageLog() {
        return usageLog;
    }

    public List<KeyRequest> getPendingRequests() {
        return pendingRequests;
    }
}
