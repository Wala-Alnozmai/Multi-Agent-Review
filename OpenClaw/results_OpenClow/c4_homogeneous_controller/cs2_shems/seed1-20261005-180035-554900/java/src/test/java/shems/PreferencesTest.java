package shems;

// File: PreferencesTest.java


import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class PreferencesTest {
    private Preferences preferences;

    @BeforeEach
    void setup() {
        preferences = new Preferences(new Range(0, 0), 0, null);
    }

    @Test
    void testGetTemperatureRange() {
        assertEquals(new Range(0, 0), preferences.getTemperatureRange());
    }

    @Test
    void testSetTemperatureRange() {
        preferences.setTemperatureRange(new Range(1, 1));
        assertEquals(new Range(1, 1), preferences.getTemperatureRange());
    }

    @Test
    void testGetElectricitySpendLimit() {
        assertEquals(0, preferences.getElectricitySpendLimit());
    }

    @Test
    void testSetElectricitySpendLimit() {
        preferences.setElectricitySpendLimit(1);
        assertEquals(1, preferences.getElectricitySpendLimit());
    }

    @Test
    void testGetEVChargeTime() {
        assertEquals(null, preferences.getEVChargeTime());
    }

    @Test
    void testSetEVChargeTime() {
        preferences.setEVChargeTime(null);
        assertEquals(null, preferences.getEVChargeTime());
    }
}
