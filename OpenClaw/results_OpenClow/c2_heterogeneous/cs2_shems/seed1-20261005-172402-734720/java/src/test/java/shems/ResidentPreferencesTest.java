package shems;

// File: ResidentPreferencesTest.java


import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class ResidentPreferencesTest {
    private ResidentPreferences preferences;

    @BeforeEach
    public void setUp() {
        preferences = new ResidentPreferences("123", "20-25", new BigDecimal("100.00"), true);
    }

    @Test
    public void testResidentPreferencesConstructor() {
        assertNotNull(preferences);
        assertEquals("123", preferences.getResidentId());
        assertEquals("20-25", preferences.getTargetTempRange());
        assertEquals(new BigDecimal("100.00"), preferences.getMaxDailySpend());
        assertTrue(preferences.isEvChargeBefore());
    }

    // Add more tests for other methods in ResidentPreferences
}
