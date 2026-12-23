package shems;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;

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
