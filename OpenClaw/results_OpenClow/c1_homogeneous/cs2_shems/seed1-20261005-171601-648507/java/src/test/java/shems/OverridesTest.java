package shems;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;

public class OverridesTest {

    @Test
    void testGetOverride() {
        assertEquals("", new Overrides().getOverride());
    }
}

// File: shems/UtilityTest.java
package shems;

import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;
