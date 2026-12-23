package shems;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;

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
