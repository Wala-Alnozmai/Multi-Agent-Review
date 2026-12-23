package shems;

// File: PreferencesTest.java


import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class PreferencesTest {

    @Test
    void testGetTemperature() {
        Preferences preferences = new Preferences();
        assertEquals(0, preferences.getTemperature());
    }

    @Test
    void testGetLighting() {
        Preferences preferences = new Preferences();
        assertFalse(preferences.getLighting());
    }

    @Test
    void testSetTemperature() {
        Preferences preferences = new Preferences();
        preferences.setTemperature(25);
        assertEquals(25, preferences.getTemperature());
    }

    @Test
    void testSetLighting() {
        Preferences preferences = new Preferences();
        preferences.setLighting(true);
        assertTrue(preferences.getLighting());
    }
}
