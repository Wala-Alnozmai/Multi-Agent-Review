package ckms;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class KeyOperationTest {
    private KeyOperation keyOperation;

    @BeforeEach
    public void setUp() {
        keyOperation = new KeyOperation("keyOperation1");
    }

    @Test
    public void testGetKeyOperationID() {
        assertEquals("keyOperation1", keyOperation.getKeyOperationID());
    }

    @Test
    public void testSetKeyOperationID() {
        keyOperation.setKeyOperationID("keyOperation2");
        assertEquals("keyOperation2", keyOperation.getKeyOperationID());
    }
}
