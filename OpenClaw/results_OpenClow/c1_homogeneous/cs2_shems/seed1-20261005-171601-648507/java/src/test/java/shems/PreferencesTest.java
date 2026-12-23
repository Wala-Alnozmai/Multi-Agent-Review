package shems;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;

public class PreferencesTest {

    @Test
    void testGetPreference() {
        assertEquals("", new Preferences().getPreference());
    }
}

// File: shems/OverridesTest.java
package shems;

import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;
