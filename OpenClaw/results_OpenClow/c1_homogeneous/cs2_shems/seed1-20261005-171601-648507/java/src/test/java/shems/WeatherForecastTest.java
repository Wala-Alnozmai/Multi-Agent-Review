package shems;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;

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
