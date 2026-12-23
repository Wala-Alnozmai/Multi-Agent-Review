package shems;

// File: ResidentTest.java


import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class ResidentTest {
    private Resident resident;

    @BeforeEach
    void setup() {
        resident = new Resident("account", new Preferences(new Range(0, 0), 0, null), new Range(0, 0), 0, 0, null);
    }

    @Test
    void testRegisterForCourse_Success() {
        assertTrue(resident.registerForCourse("courseID"));
    }

    @Test
    void testRegisterForCourse_Failure() {
        assertFalse(resident.registerForCourse(null));
    }

    @Test
    void testGetAccount() {
        assertEquals("account", resident.getAccount());
    }

    @Test
    void testSetAccount() {
        resident.setAccount("newAccount");
        assertEquals("newAccount", resident.getAccount());
    }

    @Test
    void testGetPreferences() {
        assertEquals(new Preferences(new Range(0, 0), 0, null), resident.getPreferences());
    }

    @Test
    void testSetPreferences() {
        resident.setPreferences(new Preferences(new Range(1, 1), 1, null));
        assertEquals(new Preferences(new Range(1, 1), 1, null), resident.getPreferences());
    }

    @Test
    void testGetComfortTemperatureRange() {
        assertEquals(new Range(0, 0), resident.getComfortTemperatureRange());
    }

    @Test
    void testSetComfortTemperatureRange() {
        resident.setComfortTemperatureRange(new Range(1, 1));
        assertEquals(new Range(1, 1), resident.getComfortTemperatureRange());
    }

    @Test
    void testGetTargetTemperature() {
        assertEquals(0, resident.getTargetTemperature());
    }

    @Test
    void testSetTargetTemperature() {
        resident.setTargetTemperature(1);
        assertEquals(1, resident.getTargetTemperature());
    }

    @Test
    void testGetMaximumElectricitySpendPerDay() {
        assertEquals(0, resident.getMaximumElectricitySpendPerDay());
    }

    @Test
    void testSetMaximumElectricitySpendPerDay() {
        resident.setMaximumElectricitySpendPerDay(1);
        assertEquals(1, resident.getMaximumElectricitySpendPerDay());
    }

    @Test
    void testGetPreferredEVChargeBeforeTime() {
        assertEquals(null, resident.getPreferredEVChargeBeforeTime());
    }

    @Test
    void testSetPreferredEVChargeBeforeTime() {
        resident.setPreferredEVChargeBeforeTime(null);
        assertEquals(null, resident.getPreferredEVChargeBeforeTime());
    }
}
