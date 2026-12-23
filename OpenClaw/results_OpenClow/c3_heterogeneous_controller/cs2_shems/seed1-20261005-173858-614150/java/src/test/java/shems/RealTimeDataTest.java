package shems;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class RealTimeDataTest {
    private RealTimeData realTimeData;

    @BeforeEach
    public void setUp() {
        realTimeData = new RealTimeData();
    }

    @Test
    public void testGetTemperature() {
        assertEquals(0.0, realTimeData.getTemperature());
    }

    @Test
    public void testGetHumidity() {
        assertEquals(0.0, realTimeData.getHumidity());
    }

    @Test
    public void testGetLightIntensity() {
        assertEquals(0.0, realTimeData.getLightIntensity());
    }
}
