package ckms;

// File: ckms/SecurityAdministrator.java


public class SecurityAdministrator {
    private String securityAdministratorId;

    public SecurityAdministrator(String securityAdministratorId) {
        this.securityAdministratorId = securityAdministratorId;
    }

    public String getSecurityAdministratorId() {
        return securityAdministratorId;
    }

    public void setSecurityAdministratorId(String securityAdministratorId) {
        this.securityAdministratorId = securityAdministratorId;
    }

    public void reviewKeyRequest() {
        // Implement key request review logic
    }
}
