package shems;

// File: EnergyFlowTest.java


import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import java.time.LocalDateTime;
import static org.junit.jupiter.api.Assertions.*;

public class EnergyFlowTest {
    private EnergyFlow energyFlow;

    @BeforeEach
    public void setUp() {
        LocalDateTime timestamp = LocalDateTime.now();
        energyFlow = new EnergyFlow("1", "1", new BigDecimal("100.00"), "In", timestamp);
    }

    @Test
    public void testEnergyFlowConstructor() {
        assertNotNull(energyFlow);
        assertEquals("1", energyFlow.getEnergyFlowId());
        assertEquals("1", energyFlow.getApplianceId());
        assertEquals(new BigDecimal("100.00"), energyFlow.getEnergy());
        assertEquals("In", energyFlow.getDirection());
        assertEquals(timestamp, energyFlow.getTimestamp());
    }

    // Add more tests for other methods in EnergyFlow
}
