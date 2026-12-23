package ckms;

// File: Auditor.java


public class Auditor {
    private String account;

    public Auditor(String account) {
        this.account = account;
    }

    public void reviewsKeyOperations(Key key) {
        // implement logic for reviewing key operations
    }

    public String getAccount() {
        return account;
    }

    public void setAccount(String account) {
        this.account = account;
    }
}
