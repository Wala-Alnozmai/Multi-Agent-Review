package ckms;

// File: Vault.java


import java.util.List;

public class Vault   {
    private String vaultId;
    private String environment;
    private List<Key> keys;

    public Vault(String vaultId, String environment)   {
        this.vaultId = vaultId;
        this.environment = environment;
    }

    public void assign(Key key)   {
        // assign key to vault
    }

    // getters and setters
}
