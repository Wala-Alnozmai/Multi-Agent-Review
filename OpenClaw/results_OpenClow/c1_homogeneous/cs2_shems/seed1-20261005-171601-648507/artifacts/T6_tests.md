// File: shems/ResidentTest.java
package shems;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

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

public class UtilityTest {

    @Test
    void testGetTariffSignals() {
        assertEquals(null, new Utility().getTariffSignals());
    }
}

// File: shems/WeatherForecastAPITest.java
package shems;

import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class WeatherForecastAPITest {

    @Test
    void testGetForecast() {
        assertEquals(null, new WeatherForecastAPI().getForecast());
    }
}

// File: shems/UtilityTariffAPITest.java
package shems;

import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class UtilityTariffAPITest {

    @Test
    void testGetTariff() {
        assertEquals(null, new UtilityTariffAPI().getTariff());
    }
}

// File: shems/WeatherForecastTest.java
package shems;

import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class WeatherForecastTest {

    @Test
    void testGetWeatherData() {
        assertEquals("", new WeatherForecast().getWeatherData());
    }
}

// File: shems/UtilityTariffTest.java
package shems;

import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class UtilityTariffTest {

    @Test
    void testGetTariffData() {
        assertEquals("", new UtilityTariff().getTariffData());
    }
}

// File: shems/UtilityTariffSignalsTest.java
package shems;

import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class UtilityTariffSignalsTest {

    @Test
    void testGetSignals() {
        assertEquals("", new UtilityTariffSignals().getSignals());
    }
}