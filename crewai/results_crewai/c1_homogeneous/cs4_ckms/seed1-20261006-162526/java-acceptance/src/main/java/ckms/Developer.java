package ckms;

// File: Developer.java


public class Developer {
    private String account;
    private String keyRequestId;

    public Developer(String account, String keyRequestId) {
        this.account = account;
        this.keyRequestId = keyRequestId;
    }

    public boolean registerForCourse(String courseID) {
        // implement logic for registering for a course
        return true;
    }

    public Key getKey() {
        // implement logic for getting a key
        return null;
    }

    public String getAccount() {
        return account;
    }

    public String getKeyRequestId() {
        return keyRequestId;
    }

    public void setAccount(String account) {
        this.account = account;
    }

    public void setKeyRequestId(String keyRequestId) {
        this.keyRequestId = keyRequestId;
    }
}
