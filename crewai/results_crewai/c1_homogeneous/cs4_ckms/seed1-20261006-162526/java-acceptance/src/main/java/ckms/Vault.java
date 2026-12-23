package ckms;

// File: Vault.java


import java.util.ArrayList;
import java.util.List;

public class Vault {
    private List<Key> keys = new ArrayList<>();

    public void stores(Key key) {
        keys.add(key);
    }

    public List<Key> getKeys() {
        return keys;
    }
}
