package ckms;

import java.util.ArrayList;
import java.util.List;

public class Vault {
    private String vaultID;
    private List<Key> keys;

    public Vault(String vaultID) {
        this.vaultID = vaultID;
        this.keys = new ArrayList<>();
    }

    public String getVaultID() {
        return vaultID;
    }

    public void setVaultID(String vaultID) {
        this.vaultID = vaultID;
    }

    public Key addKey(Key key) {
        keys.add(key);
        return key;
    }

    public void removeKey(Key key) {
        keys.remove(key);
    }

    public void configure(SecurityAdministrator securityAdministrator) {
        // Implement vault configuration logic here
    }
}
