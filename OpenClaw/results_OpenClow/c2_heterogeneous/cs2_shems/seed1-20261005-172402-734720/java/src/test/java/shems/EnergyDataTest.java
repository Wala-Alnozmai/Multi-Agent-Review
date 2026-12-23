package shems;

// File: EnergyDataTest.java


import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import java.time.LocalDateTime;
import static org.junit.jupiter.api.Assertions.*;

public class EnergyDataTest {
    private EnergyData energyData;

    @BeforeEach
    public void setUp() {
        LocalDateTime timestamp = LocalDateTime.now();
        energyData = new EnergyData("1", new BigDecimal("100.00"), new BigDecimal("50.00"), timestamp);
    }

    @Test
    public void testEnergyDataConstructor() {
        assertNotNull(energyData);
        assertEquals("1", energyData.getEnergyDataId());
        assertEquals(new BigDecimal("100.00"), energyData.getConsumption());
        assertEquals(new BigDecimal("50.00"), energyData.getGeneration());
        assertEquals(timestamp, energyData.getTimestamp());
    }

    // Add more tests for other methods in EnergyData
}
