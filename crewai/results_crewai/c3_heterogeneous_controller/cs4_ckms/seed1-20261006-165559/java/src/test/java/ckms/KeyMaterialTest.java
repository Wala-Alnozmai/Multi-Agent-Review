package ckms;

// File: KeyMaterialTest.java


import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class KeyMaterialTest {
    private KeyMaterial material;

    @BeforeEach
    public void setUp() {
        material = new KeyMaterial("1", "material");
    }

    @Test
    public void testEncrypt_Success() {
        Key key = new Key("1", "RSA", "AES", "Encryption", "Monthly", "2024-12-31", null, null, null, null, null, null, null);
        material.encrypt(key);
        // Assuming encrypt method does not return anything, so we check if material is encrypted with key
        assertTrue(material.getKeyMaterial().contains("encrypted"));
    }
}
