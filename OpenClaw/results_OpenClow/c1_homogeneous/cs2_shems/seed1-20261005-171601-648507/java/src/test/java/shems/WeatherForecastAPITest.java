package shems;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;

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
