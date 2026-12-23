package ckms;

// File: SecurityAdministrator.java


public class SecurityAdministrator {
    private String administratorId;
    private String identity;

    public SecurityAdministrator(String administratorId, String identity) {
        this.administratorId = administratorId;
        this.identity = identity;
    }

    public void review(KeyRequest kr) {
        // Implement the logic for reviewing a key request
    }

    public void revoke(Key key) {
        // Implement the logic for revoking a key
    }

    public String getAdministratorId() {
        return administratorId;
    }

    public String getIdentity() {
        return identity;
    }
}
