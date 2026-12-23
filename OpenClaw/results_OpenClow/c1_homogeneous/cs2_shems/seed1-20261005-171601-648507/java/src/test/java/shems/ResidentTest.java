package shems;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;

public class ResidentTest {

    private Resident resident;
    private Preferences preferences;
    private Overrides overrides;

    @BeforeEach
    void setup() {
        preferences = new Preferences();
        overrides = new Overrides();
        resident = new Resident("123456", preferences, overrides);
    }

    @Test
    void testRegisterForCourse_Success() {
        assertTrue(resident.registerForCourse("CSE101"));
    }

    @Test
    void testRegisterForCourse_Failure() {
        assertFalse(resident.registerForCourse(null));
    }

    @Test
    void testGetForecast() {
        WeatherForecastAPI weatherForecastAPI = new WeatherForecastAPI();
        resident.setWeatherForecastAPI(weatherForecastAPI);
        assertEquals(weatherForecastAPI.getForecast(), resident.getForecast());
    }

    @Test
    void testGetTariff() {
        UtilityTariffAPI utilityTariffAPI = new UtilityTariffAPI();
        resident.setUtilityTariffAPI(utilityTariffAPI);
        assertEquals(utilityTariffAPI.getTariff(), resident.getTariff());
    }

    @Test
    void testGetTariffSignals() {
        Utility utility = new Utility();
        resident.setUtility(utility);
        assertEquals(utility.getTariffSignals(), resident.getTariffSignals());
    }
}

// File: shems/PreferencesTest.java
package shems;

import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;
