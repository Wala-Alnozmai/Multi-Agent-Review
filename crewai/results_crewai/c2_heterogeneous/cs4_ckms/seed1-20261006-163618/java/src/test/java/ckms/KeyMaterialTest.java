package ckms;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class KeyMaterialTest {
    private KeyMaterial keyMaterial;

    @BeforeEach
    public void setUp() {
        keyMaterial = new KeyMaterial("keyMaterial1");
    }

    @Test
    public void testGetKeyMaterialID() {
        assertEquals("keyMaterial1", keyMaterial.getKeyMaterialID());
    }

    @Test
    public void testSetKeyMaterialID() {
        keyMaterial.setKeyMaterialID("keyMaterial2");
        assertEquals("keyMaterial2", keyMaterial.getKeyMaterialID());
    }
}
