package ckms;

public class VaultAccessToken {
    private String vaultAccessTokenID;

    public VaultAccessToken(String vaultAccessTokenID) {
        this.vaultAccessTokenID = vaultAccessTokenID;
    }

    public String getVaultAccessTokenID() {
        return vaultAccessTokenID;
    }

    public void setVaultAccessTokenID(String vaultAccessTokenID) {
        this.vaultAccessTokenID = vaultAccessTokenID;
    }
}
