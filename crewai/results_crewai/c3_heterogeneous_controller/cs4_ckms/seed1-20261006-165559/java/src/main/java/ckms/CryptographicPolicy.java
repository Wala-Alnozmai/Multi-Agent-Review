package ckms;

// File: CryptographicPolicy.java


public class CryptographicPolicy   {
    private String policyId;
    private String keyType;
    private String algorithm;
    private String intendedUse;
    private String rotationSchedule;
    private int expirationDuration;
    private VaultPartitionConfig vaultPartitionConfig;

    public CryptographicPolicy(String policyId, String keyType, String algorithm, String intendedUse, String rotationSchedule, int expirationDuration, VaultPartitionConfig vaultPartitionConfig)   {
        this.policyId = policyId;
        this.keyType = keyType;
        this.algorithm = algorithm;
        this.intendedUse = intendedUse;
        this.rotationSchedule = rotationSchedule;
        this.expirationDuration = expirationDuration;
        this.vaultPartitionConfig = vaultPartitionConfig;
    }

    // getters and setters
}
