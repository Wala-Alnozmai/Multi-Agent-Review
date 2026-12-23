package ckms;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class ByteTest {
    private Byte byteArray;

    @BeforeEach
    public void setUp() {
        byteArray = new Byte();
    }

    @Test
    public void testGetByteArray() {
        assertNotNull(byteArray.getByteArray());
    }

    @Test
    public void testSetByteArray() {
        byte[] bytes = new byte[]{1, 2, 3};
        byteArray.setByteArray(bytes);
        assertArrayEquals(bytes, byteArray.getByteArray());
    }
}
