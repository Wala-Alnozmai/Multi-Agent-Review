package ckms;

// File: KeyMaterial.java


public class KeyMaterial   {
    private String keyMaterialId;
    private String keyMaterial;

    public KeyMaterial(String keyMaterialId, String keyMaterial)   {
        this.keyMaterialId = keyMaterialId;
        this.keyMaterial = keyMaterial;
    }

    public void encrypt(Key key)   {
        // encrypt keyMaterial with key
    }

    // getters and setters
}
