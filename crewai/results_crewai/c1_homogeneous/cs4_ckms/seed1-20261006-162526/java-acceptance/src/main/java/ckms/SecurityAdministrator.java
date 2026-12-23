package ckms;

// File: SecurityAdministrator.java


public class SecurityAdministrator {
    private String account;

    public SecurityAdministrator(String account) {
        this.account = account;
    }

    public void reviewsKeyRequest(KeyRequest keyRequest) {
        // implement logic for reviewing a key request
    }

    public String getAccount() {
        return account;
    }

    public void setAccount(String account) {
        this.account = account;
    }
}
