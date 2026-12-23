package ckms;

// File: ckms/CryptographicPolicy.java


public class CryptographicPolicy {
    private String policyId;
    private String policyName;
    private String policyDescription;

    public CryptographicPolicy(String policyId, String policyName, String policyDescription) {
        this.policyId = policyId;
        this.policyName = policyName;
        this.policyDescription = policyDescription;
    }

    public String getPolicyId() {
        return policyId;
    }

    public void setPolicyId(String policyId) {
        this.policyId = policyId;
    }

    public String getPolicyName() {
        return policyName;
    }

    public void setPolicyName(String policyName) {
        this.policyName = policyName;
    }

    public String getPolicyDescription() {
        return policyDescription;
    }

    public void setPolicyDescription(String policyDescription) {
        this.policyDescription = policyDescription;
    }

    public void appliesTo() {
        // Implement applies to logic
    }
}
