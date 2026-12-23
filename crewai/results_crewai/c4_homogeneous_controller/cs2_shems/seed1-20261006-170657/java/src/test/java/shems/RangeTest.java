package shems;

// File: RangeTest.java


import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class RangeTest {
    private Range range;

    @BeforeEach
    void setup() {
        range = new Range(0, 0);
    }

    @Test
    void testGetMin() {
        assertEquals(0, range.getMin());
    }

    @Test
    void testSetMin() {
        range.setMin(1);
        assertEquals(1, range.getMin());
    }

    @Test
    void testGetMax() {
        assertEquals(0, range.getMax());
    }

    @Test
    void testSetMax() {
        range.setMax(1);
        assertEquals(1, range.getMax());
    }
}
