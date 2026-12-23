package shems;

// File: SolarGenerationForecastTest.java


import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import java.time.LocalDateTime;
import static org.junit.jupiter.api.Assertions.*;

public class SolarGenerationForecastTest {
    private SolarGenerationForecast forecast;

    @BeforeEach
    public void setUp() {
        LocalDateTime time = LocalDateTime.now();
        forecast = new SolarGenerationForecast("1", time, new BigDecimal("100.00"));
    }

    @Test
    public void testSolarGenerationForecastConstructor() {
        assertNotNull(forecast);
        assertEquals("1", forecast.getForecastId());
        assertEquals(time, forecast.getTime());
        assertEquals(new BigDecimal("100.00"), forecast.getGeneration());
    }

    // Add more tests for other methods in SolarGenerationForecast
}
