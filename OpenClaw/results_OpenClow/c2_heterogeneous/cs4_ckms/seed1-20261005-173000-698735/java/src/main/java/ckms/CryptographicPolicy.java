package ckms;

public class CryptographicPolicy {
    private String cryptographicPolicyID;
    private SecurityAdministrator securityAdministrator;

    public CryptographicPolicy(String cryptographicPolicyID) {
        this.cryptographicPolicyID = cryptographicPolicyID;
    }

    public String getCryptographicPolicyID() {
        return cryptographicPolicyID;
    }

    public void setCryptographicPolicyID(String cryptographicPolicyID) {
        this.cryptographicPolicyID = cryptographicPolicyID;
    }

    public SecurityAdministrator getSecurityAdministrator() {
        return securityAdministrator;
    }

    public void setSecurityAdministrator(SecurityAdministrator securityAdministrator) {
        this.securityAdministrator = securityAdministrator;
    }
}
